"""Validate dataset quality and integrity."""

import argparse
import json
from pathlib import Path

import soundfile as sf
from loguru import logger
from tqdm import tqdm


def validate_audio(audio_path: Path, min_duration: float = 0.5, max_duration: float = 30.0) -> dict:
    """Validate a single audio file.
    
    Returns:
        Validation result with errors if any
    """
    errors = []
    warnings = []
    
    if not audio_path.exists():
        return {"valid": False, "errors": ["File not found"]}
    
    try:
        info = sf.info(audio_path)
        duration = info.duration
        sample_rate = info.samplerate
        channels = info.channels
        
        # Check duration
        if duration < min_duration:
            errors.append(f"Too short: {duration:.2f}s < {min_duration}s")
        elif duration > max_duration:
            warnings.append(f"Long audio: {duration:.2f}s > {max_duration}s")
        
        # Check sample rate
        if sample_rate != 16000:
            warnings.append(f"Non-standard sample rate: {sample_rate}")
        
        # Check channels
        if channels != 1:
            warnings.append(f"Not mono: {channels} channels")
        
        return {
            "valid": len(errors) == 0,
            "duration": duration,
            "sample_rate": sample_rate,
            "channels": channels,
            "errors": errors,
            "warnings": warnings,
        }
        
    except Exception as e:
        return {"valid": False, "errors": [f"Failed to read: {e}"]}


def validate_dataset(
    manifest_path: Path,
    base_dir: Path | None = None,
    check_text: bool = True,
    min_text_length: int = 1,
) -> dict:
    """Validate entire dataset from manifest.
    
    Args:
        manifest_path: Path to manifest file (JSON or JSONL)
        base_dir: Base directory for audio paths
        check_text: Validate transcription text
        min_text_length: Minimum text length
    
    Returns:
        Validation summary
    """
    base_dir = base_dir or manifest_path.parent
    
    # Load samples
    samples = []
    if manifest_path.suffix == ".jsonl":
        with open(manifest_path) as f:
            samples = [json.loads(line) for line in f]
    else:
        with open(manifest_path) as f:
            data = json.load(f)
            samples = data.get("samples", [])
    
    logger.info(f"Validating {len(samples)} samples...")
    
    results = {
        "total": len(samples),
        "valid": 0,
        "invalid": 0,
        "warnings": 0,
        "issues": [],
        "stats": {
            "total_duration": 0.0,
            "languages": {},
        },
    }
    
    for sample in tqdm(samples, desc="Validating"):
        audio_path = base_dir / sample.get("output_path", sample.get("audio_path", ""))
        
        # Validate audio
        audio_result = validate_audio(audio_path)
        
        # Validate text
        text_errors = []
        if check_text:
            text = sample.get("text", "")
            if len(text.strip()) < min_text_length:
                text_errors.append(f"Text too short: {len(text)} chars")
        
        # Aggregate results
        all_errors = audio_result.get("errors", []) + text_errors
        all_warnings = audio_result.get("warnings", [])
        
        if all_errors:
            results["invalid"] += 1
            results["issues"].append({
                "id": sample.get("id", str(audio_path)),
                "errors": all_errors,
                "warnings": all_warnings,
            })
        else:
            results["valid"] += 1
            results["stats"]["total_duration"] += audio_result.get("duration", 0)
            
            lang = sample.get("language", "unknown")
            results["stats"]["languages"][lang] = results["stats"]["languages"].get(lang, 0) + 1
        
        if all_warnings:
            results["warnings"] += 1
    
    # Summary
    results["stats"]["avg_duration"] = (
        results["stats"]["total_duration"] / results["valid"]
        if results["valid"] > 0 else 0
    )
    
    logger.info(f"Validation complete: {results['valid']}/{results['total']} valid")
    logger.info(f"Total duration: {results['stats']['total_duration'] / 3600:.2f} hours")
    
    return results


def main():
    parser = argparse.ArgumentParser(description="Validate dataset")
    parser.add_argument(
        "--manifest",
        type=Path,
        required=True,
        help="Manifest file path",
    )
    parser.add_argument(
        "--base-dir",
        type=Path,
        help="Base directory for audio paths",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Output validation report path",
    )
    parser.add_argument(
        "--no-check-text",
        action="store_true",
        help="Skip text validation",
    )
    
    args = parser.parse_args()
    
    results = validate_dataset(
        manifest_path=args.manifest,
        base_dir=args.base_dir,
        check_text=not args.no_check_text,
    )
    
    if args.output:
        with open(args.output, "w") as f:
            json.dump(results, f, indent=2)
        logger.info(f"Saved report to {args.output}")
    else:
        print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
