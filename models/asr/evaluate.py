#!/usr/bin/env python3
"""Evaluate ASR model and compute WER metrics."""

import argparse
import json
from pathlib import Path

import torch
from datasets import Audio, Dataset
from evaluate import load
from loguru import logger
from tqdm import tqdm
from transformers import WhisperForConditionalGeneration, WhisperProcessor


def load_test_data(manifest_path: Path) -> Dataset:
    """Load test dataset from manifest."""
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
    dataset = dataset.cast_column("audio", Audio(sampling_rate=16000))
    return dataset


def evaluate_model(
    model_path: str,
    test_manifest: Path,
    language: str = "hi",
    device: str = "cuda" if torch.cuda.is_available() else "cpu",
) -> dict:
    """Evaluate model on test set.
    
    Returns:
        Dictionary with WER and per-language metrics
    """
    # Load model and processor
    logger.info(f"Loading model from {model_path}")
    processor = WhisperProcessor.from_pretrained(model_path)
    model = WhisperForConditionalGeneration.from_pretrained(model_path)
    model.to(device)
    model.eval()
    
    # Load test data
    test_data = load_test_data(test_manifest)
    logger.info(f"Loaded {len(test_data)} test samples")
    
    # WER metric
    wer_metric = load("wer")
    
    predictions = []
    references = []
    per_language_results: dict[str, dict] = {}
    
    # Process samples
    for sample in tqdm(test_data, desc="Evaluating"):
        audio = sample["audio"]["array"]
        reference = sample["text"]
        lang = sample["language"]
        
        # Prepare input
        inputs = processor(
            audio,
            sampling_rate=16000,
            return_tensors="pt",
        ).input_features.to(device)
        
        # Generate
        with torch.no_grad():
            generated_ids = model.generate(
                inputs,
                language=language,
                task="transcribe",
                max_new_tokens=225,
            )
        
        # Decode
        prediction = processor.batch_decode(
            generated_ids,
            skip_special_tokens=True,
        )[0]
        
        predictions.append(prediction)
        references.append(reference)
        
        # Track per-language
        if lang not in per_language_results:
            per_language_results[lang] = {"predictions": [], "references": []}
        per_language_results[lang]["predictions"].append(prediction)
        per_language_results[lang]["references"].append(reference)
    
    # Compute overall WER
    overall_wer = wer_metric.compute(predictions=predictions, references=references)
    
    # Compute per-language WER
    language_wer = {}
    for lang, data in per_language_results.items():
        lang_wer = wer_metric.compute(
            predictions=data["predictions"],
            references=data["references"],
        )
        language_wer[lang] = {
            "wer": lang_wer,
            "samples": len(data["predictions"]),
        }
    
    results = {
        "overall_wer": overall_wer,
        "total_samples": len(predictions),
        "per_language": language_wer,
    }
    
    return results


def main():
    parser = argparse.ArgumentParser(description="Evaluate ASR model")
    parser.add_argument(
        "--model",
        type=str,
        required=True,
        help="Model path or HuggingFace model name",
    )
    parser.add_argument(
        "--test-manifest",
        type=Path,
        required=True,
        help="Test manifest JSONL file",
    )
    parser.add_argument(
        "--language",
        type=str,
        default="hi",
        help="Target language code",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Output JSON file for results",
    )
    
    args = parser.parse_args()
    
    results = evaluate_model(
        model_path=args.model,
        test_manifest=args.test_manifest,
        language=args.language,
    )
    
    # Print results
    logger.info(f"Overall WER: {results['overall_wer']:.4f}")
    for lang, data in results["per_language"].items():
        logger.info(f"  {lang}: WER={data['wer']:.4f} ({data['samples']} samples)")
    
    # Save results
    if args.output:
        with open(args.output, "w") as f:
            json.dump(results, f, indent=2)
        logger.info(f"Results saved to {args.output}")


if __name__ == "__main__":
    main()
