"""Download VAANI dataset from Hugging Face with progress and resume support."""

import argparse
import hashlib
import json
from pathlib import Path
from typing import Literal

from datasets import load_dataset
from loguru import logger
from tqdm import tqdm


def download_vaani(
    output_dir: Path,
    languages: list[str] | None = None,
    split: Literal["train", "validation", "test"] | None = None,
    max_samples: int | None = None,
    force: bool = False,
) -> dict[str, int]:
    """Download VAANI dataset subsets.
    
    Args:
        output_dir: Directory to save downloaded data
        languages: Languages to download (default: ["hi", "en"])
        split: Specific split to download (default: all)
        max_samples: Limit samples per language (for testing)
        force: Re-download even if exists
    
    Returns:
        Dict with counts per language
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    languages = languages or ["hi", "en"]
    counts: dict[str, int] = {}
    
    logger.info(f"Downloading VAANI dataset: languages={languages}")
    
    # VAANI dataset on HuggingFace
    # Note: Actual dataset name may vary - using placeholder
    dataset_name = "ai4bharat/vaani"
    
    for lang in languages:
        lang_dir = output_dir / lang
        manifest_path = lang_dir / "manifest.json"
        
        # Check if already downloaded
        if manifest_path.exists() and not force:
            with open(manifest_path) as f:
                existing = json.load(f)
            logger.info(f"Language {lang} already downloaded: {existing['count']} samples")
            counts[lang] = existing["count"]
            continue
        
        lang_dir.mkdir(parents=True, exist_ok=True)
        audio_dir = lang_dir / "audio"
        audio_dir.mkdir(exist_ok=True)
        
        try:
            # Load dataset for this language
            logger.info(f"Loading {lang} subset...")
            ds = load_dataset(
                dataset_name,
                lang,
                split=split,
                trust_remote_code=True,
            )
            
            if max_samples:
                ds = ds.select(range(min(max_samples, len(ds))))
            
            samples = []
            for idx, item in enumerate(tqdm(ds, desc=f"Processing {lang}")):
                # Save audio file
                audio_path = audio_dir / f"{idx:06d}.wav"
                
                # Handle audio data (format varies by dataset)
                if "audio" in item:
                    audio_array = item["audio"]["array"]
                    sample_rate = item["audio"]["sampling_rate"]
                    
                    import soundfile as sf
                    sf.write(audio_path, audio_array, sample_rate)
                
                # Record metadata
                samples.append({
                    "id": f"{lang}_{idx:06d}",
                    "audio_path": str(audio_path.relative_to(output_dir)),
                    "text": item.get("text", item.get("sentence", "")),
                    "language": lang,
                    "duration": len(audio_array) / sample_rate if "audio" in item else None,
                })
            
            # Save manifest
            manifest = {
                "language": lang,
                "count": len(samples),
                "samples": samples,
            }
            with open(manifest_path, "w") as f:
                json.dump(manifest, f, indent=2, ensure_ascii=False)
            
            counts[lang] = len(samples)
            logger.info(f"Downloaded {lang}: {len(samples)} samples")
            
        except Exception as e:
            logger.error(f"Failed to download {lang}: {e}")
            counts[lang] = 0
    
    logger.info(f"Download complete: {counts}")
    return counts


def main():
    parser = argparse.ArgumentParser(description="Download VAANI dataset")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/raw"),
        help="Output directory",
    )
    parser.add_argument(
        "--languages",
        nargs="+",
        default=["hi", "en"],
        help="Languages to download",
    )
    parser.add_argument(
        "--split",
        choices=["train", "validation", "test"],
        help="Specific split",
    )
    parser.add_argument(
        "--max-samples",
        type=int,
        help="Max samples per language (for testing)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force re-download",
    )
    
    args = parser.parse_args()
    download_vaani(
        output_dir=args.output_dir,
        languages=args.languages,
        split=args.split,
        max_samples=args.max_samples,
        force=args.force,
    )


if __name__ == "__main__":
    main()
