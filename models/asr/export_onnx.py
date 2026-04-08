#!/usr/bin/env python3
"""Export Whisper model to ONNX format."""

import argparse
from pathlib import Path

from loguru import logger
from optimum.onnxruntime import ORTModelForSpeechSeq2Seq
from transformers import WhisperProcessor


def export_to_onnx(
    model_path: str,
    output_dir: Path,
) -> None:
    """Export Whisper model to ONNX.
    
    Args:
        model_path: HuggingFace model name or local path
        output_dir: Directory to save ONNX model
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Exporting {model_path} to ONNX...")
    
    # Load and export model
    model = ORTModelForSpeechSeq2Seq.from_pretrained(
        model_path,
        export=True,
    )
    
    # Save model
    model.save_pretrained(output_dir)
    
    # Also save processor
    processor = WhisperProcessor.from_pretrained(model_path)
    processor.save_pretrained(output_dir)
    
    logger.info(f"ONNX model saved to {output_dir}")
    
    # List exported files
    for f in output_dir.glob("*.onnx"):
        size_mb = f.stat().st_size / (1024 * 1024)
        logger.info(f"  {f.name}: {size_mb:.1f} MB")


def main():
    parser = argparse.ArgumentParser(description="Export Whisper to ONNX")
    parser.add_argument(
        "--model",
        type=str,
        required=True,
        help="Model path or HuggingFace model name",
    )
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="Output directory for ONNX model",
    )
    
    args = parser.parse_args()
    
    export_to_onnx(
        model_path=args.model,
        output_dir=args.output,
    )


if __name__ == "__main__":
    main()
