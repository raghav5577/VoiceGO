"""Preprocess audio files: normalize to 16kHz mono WAV."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf
from loguru import logger
from tqdm import tqdm

# Target audio format
TARGET_SR = 16000
TARGET_CHANNELS = 1


def normalize_audio(
    input_path: Path,
    output_path: Path,
    target_sr: int = TARGET_SR,
    trim_silence: bool = True,
    normalize_volume: bool = True,
) -> dict | None:
    """Normalize a single audio file.
    
    Args:
        input_path: Input audio file
        output_path: Output WAV file
        target_sr: Target sample rate
        trim_silence: Remove leading/trailing silence
        normalize_volume: Normalize volume to -3dB
    
    Returns:
        Metadata dict or None on failure
    """
    try:
        # Load audio
        audio, sr = librosa.load(input_path, sr=target_sr, mono=True)
        
        # Trim silence
        if trim_silence:
            audio, _ = librosa.effects.trim(audio, top_db=30)
        
        # Normalize volume
        if normalize_volume:
            peak = np.max(np.abs(audio))
            if peak > 0:
                target_peak = 10 ** (-3 / 20)  # -3dB
                audio = audio * (target_peak / peak)
        
        # Ensure output directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Save as WAV
        sf.write(output_path, audio, target_sr)
        
        duration = len(audio) / target_sr
        
        return {
            "input_path": str(input_path),
            "output_path": str(output_path),
            "duration": round(duration, 3),
            "sample_rate": target_sr,
            "samples": len(audio),
        }
        
    except Exception as e:
        logger.error(f"Failed to process {input_path}: {e}")
        return None


def preprocess_dataset(
    input_dir: Path,
    output_dir: Path,
    manifest_path: Path | None = None,
    num_workers: int = 4,
    skip_existing: bool = True,
) -> list[dict]:
    """Preprocess all audio files in a directory.
    
    Args:
        input_dir: Directory with raw audio
        output_dir: Directory for processed audio
        manifest_path: Path to input manifest JSON (optional)
        num_workers: Number of parallel workers
        skip_existing: Skip already processed files
    
    Returns:
        List of processed file metadata
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Get list of files to process
    if manifest_path and manifest_path.exists():
        with open(manifest_path) as f:
            manifest = json.load(f)
        samples = manifest.get("samples", [])
        audio_files = [(input_dir.parent / s["audio_path"], s) for s in samples]
    else:
        audio_files = [
            (f, {"text": "", "language": "unknown"})
            for f in input_dir.rglob("*.wav")
        ]
    
    logger.info(f"Processing {len(audio_files)} audio files...")
    
    results = []
    tasks = []
    
    for input_path, metadata in audio_files:
        # Determine output path
        if input_dir in input_path.parents:
            rel_path = input_path.relative_to(input_dir)
        else:
            rel_path = input_path.name
        output_path = output_dir / rel_path
        
        if skip_existing and output_path.exists():
            continue
        
        tasks.append((input_path, output_path, metadata))
    
    if not tasks:
        logger.info("All files already processed")
        return results
    
    # Process in parallel
    with ProcessPoolExecutor(max_workers=num_workers) as executor:
        futures = {
            executor.submit(normalize_audio, inp, out): (inp, out, meta)
            for inp, out, meta in tasks
        }
        
        for future in tqdm(as_completed(futures), total=len(futures), desc="Normalizing"):
            inp, out, meta = futures[future]
            result = future.result()
            
            if result:
                result.update({
                    "text": meta.get("text", ""),
                    "language": meta.get("language", "unknown"),
                })
                results.append(result)
    
    logger.info(f"Processed {len(results)} files successfully")
    return results


def main():
    parser = argparse.ArgumentParser(description="Preprocess audio files")
    parser.add_argument(
        "--input-dir",
        type=Path,
        required=True,
        help="Input directory with raw audio",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        required=True,
        help="Output directory for processed audio",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        help="Input manifest JSON file",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="Number of parallel workers",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Reprocess existing files",
    )
    
    args = parser.parse_args()
    
    results = preprocess_dataset(
        input_dir=args.input_dir,
        output_dir=args.output_dir,
        manifest_path=args.manifest,
        num_workers=args.workers,
        skip_existing=not args.force,
    )
    
    # Save results
    output_manifest = args.output_dir / "processed_manifest.json"
    with open(output_manifest, "w") as f:
        json.dump({"samples": results, "count": len(results)}, f, indent=2)
    
    logger.info(f"Saved manifest to {output_manifest}")


if __name__ == "__main__":
    main()
