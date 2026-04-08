"""Create stratified train/validation/test splits."""

import argparse
import json
import random
from collections import defaultdict
from pathlib import Path

from loguru import logger


def create_splits(
    manifest_path: Path,
    output_dir: Path,
    train_ratio: float = 0.8,
    val_ratio: float = 0.1,
    test_ratio: float = 0.1,
    seed: int = 42,
    stratify_by: str = "language",
) -> dict[str, int]:
    """Create stratified splits from a manifest file.
    
    Args:
        manifest_path: Path to processed manifest JSON
        output_dir: Directory to save split JSONL files
        train_ratio: Training set ratio
        val_ratio: Validation set ratio
        test_ratio: Test set ratio
        seed: Random seed for reproducibility
        stratify_by: Field to stratify by
    
    Returns:
        Dict with split counts
    """
    assert abs(train_ratio + val_ratio + test_ratio - 1.0) < 0.001, "Ratios must sum to 1"
    
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load manifest
    with open(manifest_path) as f:
        manifest = json.load(f)
    
    samples = manifest.get("samples", [])
    logger.info(f"Loaded {len(samples)} samples")
    
    # Group by stratification key
    groups: dict[str, list] = defaultdict(list)
    for sample in samples:
        key = sample.get(stratify_by, "unknown")
        groups[key].append(sample)
    
    logger.info(f"Groups by {stratify_by}: {dict((k, len(v)) for k, v in groups.items())}")
    
    # Split each group
    random.seed(seed)
    splits: dict[str, list] = {"train": [], "val": [], "test": []}
    
    for key, items in groups.items():
        random.shuffle(items)
        n = len(items)
        
        train_end = int(n * train_ratio)
        val_end = train_end + int(n * val_ratio)
        
        splits["train"].extend(items[:train_end])
        splits["val"].extend(items[train_end:val_end])
        splits["test"].extend(items[val_end:])
    
    # Shuffle splits
    for split in splits.values():
        random.shuffle(split)
    
    # Save as JSONL
    counts = {}
    for split_name, items in splits.items():
        output_path = output_dir / f"{split_name}.jsonl"
        with open(output_path, "w") as f:
            for item in items:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        
        counts[split_name] = len(items)
        logger.info(f"Saved {split_name}: {len(items)} samples -> {output_path}")
    
    # Save split info
    info = {
        "seed": seed,
        "stratify_by": stratify_by,
        "ratios": {"train": train_ratio, "val": val_ratio, "test": test_ratio},
        "counts": counts,
    }
    with open(output_dir / "split_info.json", "w") as f:
        json.dump(info, f, indent=2)
    
    return counts


def main():
    parser = argparse.ArgumentParser(description="Create train/val/test splits")
    parser.add_argument(
        "--manifest",
        type=Path,
        required=True,
        help="Input manifest JSON",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/processed"),
        help="Output directory",
    )
    parser.add_argument(
        "--train-ratio",
        type=float,
        default=0.8,
        help="Training set ratio",
    )
    parser.add_argument(
        "--val-ratio",
        type=float,
        default=0.1,
        help="Validation set ratio",
    )
    parser.add_argument(
        "--test-ratio",
        type=float,
        default=0.1,
        help="Test set ratio",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed",
    )
    
    args = parser.parse_args()
    
    create_splits(
        manifest_path=args.manifest,
        output_dir=args.output_dir,
        train_ratio=args.train_ratio,
        val_ratio=args.val_ratio,
        test_ratio=args.test_ratio,
        seed=args.seed,
    )


if __name__ == "__main__":
    main()
