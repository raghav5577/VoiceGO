#!/usr/bin/env python3
"""Whisper LoRA fine-tuning on VAANI dataset.

This script fine-tunes a Whisper model using LoRA (Low-Rank Adaptation)
for efficient training on the VAANI dataset.

Usage:
    python train_whisper_lora.py --config training_config.yaml
    python train_whisper_lora.py --config training_config.yaml --resume checkpoints/latest
"""

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import torch
import yaml
from datasets import Audio, Dataset
from loguru import logger
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import (
    Seq2SeqTrainer,
    Seq2SeqTrainingArguments,
    WhisperForConditionalGeneration,
    WhisperProcessor,
)
from transformers.trainer_callback import EarlyStoppingCallback


@dataclass
class DataCollatorSpeechSeq2Seq:
    """Data collator for Whisper training."""
    
    processor: WhisperProcessor
    decoder_start_token_id: int
    
    def __call__(self, features: list[dict[str, Any]]) -> dict[str, torch.Tensor]:
        # Separate inputs and labels
        input_features = [{"input_features": f["input_features"]} for f in features]
        label_features = [{"input_ids": f["labels"]} for f in features]
        
        # Pad inputs
        batch = self.processor.feature_extractor.pad(input_features, return_tensors="pt")
        
        # Pad labels
        labels_batch = self.processor.tokenizer.pad(label_features, return_tensors="pt")
        
        # Replace padding with -100 for loss calculation
        labels = labels_batch["input_ids"].masked_fill(
            labels_batch.attention_mask.ne(1), -100
        )
        
        # Remove decoder_start_token if present
        if (labels[:, 0] == self.decoder_start_token_id).all().cpu().item():
            labels = labels[:, 1:]
        
        batch["labels"] = labels
        
        return batch


def load_config(config_path: Path) -> dict:
    """Load training configuration from YAML."""
    with open(config_path) as f:
        return yaml.safe_load(f)


def load_dataset_from_manifest(manifest_path: Path, sample_rate: int = 16000) -> Dataset:
    """Load dataset from JSONL manifest."""
    samples = []
    with open(manifest_path) as f:
        for line in f:
            sample = json.loads(line)
            samples.append({
                "audio": sample["output_path"],
                "text": sample["text"],
                "language": sample.get("language", "hi"),
            })
    
    dataset = Dataset.from_list(samples)
    dataset = dataset.cast_column("audio", Audio(sampling_rate=sample_rate))
    
    return dataset


def prepare_dataset(
    dataset: Dataset,
    processor: WhisperProcessor,
    language: str,
    task: str = "transcribe",
    max_audio_length: int = 480000,  # 30 seconds at 16kHz
) -> Dataset:
    """Prepare dataset for training."""
    
    def prepare_sample(sample):
        # Load and preprocess audio
        audio = sample["audio"]
        
        # Truncate if too long
        if len(audio["array"]) > max_audio_length:
            audio["array"] = audio["array"][:max_audio_length]
        
        # Extract features
        input_features = processor.feature_extractor(
            audio["array"],
            sampling_rate=audio["sampling_rate"],
            return_tensors="pt",
        ).input_features[0]
        
        # Tokenize labels
        labels = processor.tokenizer(
            sample["text"],
            return_tensors="pt",
        ).input_ids[0]
        
        return {
            "input_features": input_features,
            "labels": labels,
        }
    
    # Set language and task
    processor.tokenizer.set_prefix_tokens(language=language, task=task)
    
    # Process dataset
    dataset = dataset.map(
        prepare_sample,
        remove_columns=dataset.column_names,
        num_proc=4,
    )
    
    return dataset


def compute_metrics(pred, processor: WhisperProcessor):
    """Compute WER metric."""
    from evaluate import load
    
    wer_metric = load("wer")
    
    pred_ids = pred.predictions
    label_ids = pred.label_ids
    
    # Replace -100 with pad token
    label_ids[label_ids == -100] = processor.tokenizer.pad_token_id
    
    # Decode predictions and labels
    pred_str = processor.tokenizer.batch_decode(pred_ids, skip_special_tokens=True)
    label_str = processor.tokenizer.batch_decode(label_ids, skip_special_tokens=True)
    
    wer = wer_metric.compute(predictions=pred_str, references=label_str)
    
    return {"wer": wer}


def main():
    parser = argparse.ArgumentParser(description="Fine-tune Whisper with LoRA")
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("models/asr/training_config.yaml"),
        help="Path to training config YAML",
    )
    parser.add_argument(
        "--resume",
        type=Path,
        help="Resume from checkpoint",
    )
    args = parser.parse_args()
    
    # Load config
    config = load_config(args.config)
    logger.info(f"Loaded config from {args.config}")
    
    # Load processor
    processor = WhisperProcessor.from_pretrained(config["model"]["name"])
    
    # Load model
    logger.info(f"Loading model: {config['model']['name']}")
    model = WhisperForConditionalGeneration.from_pretrained(
        config["model"]["name"],
        load_in_8bit=False,
        torch_dtype=torch.float16 if config["training"]["fp16"] else torch.float32,
    )
    
    # Prepare for LoRA
    model = prepare_model_for_kbit_training(model)
    
    # Configure LoRA
    lora_config = LoraConfig(
        r=config["lora"]["r"],
        lora_alpha=config["lora"]["alpha"],
        lora_dropout=config["lora"]["dropout"],
        target_modules=config["lora"]["target_modules"],
        bias="none",
        task_type="SEQ_2_SEQ_LM",
    )
    
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()
    
    # Load datasets
    logger.info("Loading datasets...")
    train_dataset = load_dataset_from_manifest(
        Path(config["data"]["train_manifest"]),
        config["data"]["sample_rate"],
    )
    val_dataset = load_dataset_from_manifest(
        Path(config["data"]["val_manifest"]),
        config["data"]["sample_rate"],
    )
    
    # Prepare datasets
    logger.info("Preparing datasets...")
    train_dataset = prepare_dataset(
        train_dataset,
        processor,
        config["model"]["language"],
        config["model"]["task"],
        max_audio_length=int(
            config["data"]["max_audio_length_seconds"] * config["data"]["sample_rate"]
        ),
    )
    val_dataset = prepare_dataset(
        val_dataset,
        processor,
        config["model"]["language"],
        config["model"]["task"],
        max_audio_length=int(
            config["data"]["max_audio_length_seconds"] * config["data"]["sample_rate"]
        ),
    )
    
    logger.info(f"Train samples: {len(train_dataset)}, Val samples: {len(val_dataset)}")
    
    # Data collator
    data_collator = DataCollatorSpeechSeq2Seq(
        processor=processor,
        decoder_start_token_id=model.config.decoder_start_token_id,
    )
    
    # Training arguments
    training_args = Seq2SeqTrainingArguments(
        output_dir=config["training"]["output_dir"],
        num_train_epochs=config["training"]["num_epochs"],
        per_device_train_batch_size=config["training"]["batch_size"],
        per_device_eval_batch_size=config["training"]["batch_size"],
        gradient_accumulation_steps=config["training"]["gradient_accumulation_steps"],
        learning_rate=config["training"]["learning_rate"],
        warmup_steps=config["training"]["warmup_steps"],
        weight_decay=config["training"]["weight_decay"],
        max_grad_norm=config["training"]["max_grad_norm"],
        fp16=config["training"]["fp16"],
        eval_strategy=config["training"]["eval_strategy"],
        eval_steps=config["training"]["eval_steps"],
        save_steps=config["training"]["save_steps"],
        save_total_limit=config["training"]["save_total_limit"],
        logging_steps=config["training"]["logging_steps"],
        report_to=config["training"]["report_to"],
        load_best_model_at_end=True,
        metric_for_best_model="wer",
        greater_is_better=False,
        predict_with_generate=True,
        generation_max_length=225,
    )
    
    # Callbacks
    callbacks = []
    if config["early_stopping"]["enabled"]:
        callbacks.append(
            EarlyStoppingCallback(
                early_stopping_patience=config["early_stopping"]["patience"],
            )
        )
    
    # Trainer
    trainer = Seq2SeqTrainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        data_collator=data_collator,
        compute_metrics=lambda pred: compute_metrics(pred, processor),
        callbacks=callbacks,
    )
    
    # Train
    logger.info("Starting training...")
    if args.resume:
        trainer.train(resume_from_checkpoint=str(args.resume))
    else:
        trainer.train()
    
    # Save final model
    logger.info("Saving final model...")
    model.save_pretrained(f"{config['training']['output_dir']}/final")
    processor.save_pretrained(f"{config['training']['output_dir']}/final")
    
    logger.info("Training complete!")


if __name__ == "__main__":
    main()
