
from pathlib import Path
import re
import json
import argparse


IGNORE_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    "data",
    "datasets",
}

SUPPORTED_EXTENSIONS = {
    ".py", ".yaml", ".yml", ".json",
    ".toml", ".md", ".txt", ".sh"
}

MAX_FILE_SIZE = 1_000_000

EVIDENCE_PATTERNS = {
    "random_seed": [
        r"random_seed",
        r"random_state",
        r"manual_seed",
        r"np\.random\.seed",
        r"random\.seed",
    ],
    "dataset_split": [
        r"train_test_split",
        r"StratifiedKFold",
        r"train_test",
        r"validation_split",
        r"random_split",
    ],
    "deterministic_execution": [
        r"deterministic",
        r"use_deterministic_algorithms",
        r"cudnn\.deterministic",
    ],
    "experiment_configuration": [
        r"argparse",
        r"ArgumentParser",
        r"OmegaConf",
        r"yaml\.safe_load",
        r"config\.json",
    ],
}


def collect_source_files(root: Path):
    files = []

    for path in root.rglob("*"):
        if not path.is_file():
            continue

        if any(part in IGNORE_DIRS for part in path.parts):
            continue

        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        try:
            if path.stat().st_size > MAX_FILE_SIZE:
                continue
        except OSError:
            continue

        files.append(path)

    return files


def inspect_experiment_evidence(root: Path):
    files = collect_source_files(root)

    findings = {}

    for category, patterns in EVIDENCE_PATTERNS.items():
        matches = []

        for path in files:
            try:
                content = path.read_text(
                    encoding="utf-8",
                    errors="replace"
                )
            except OSError:
                continue

            for pattern in patterns:
                if re.search(pattern, content, re.IGNORECASE):
                    matches.append({
                        "file": str(path.relative_to(root)),
                        "pattern": pattern,
                    })

        findings[category] = {
            "status": "evidence_found" if matches else "not_found",
            "matches": matches,
        }

    return {
        "audit_type": "Static experiment evidence inspection",
        "files_scanned": len(files),
        "findings": findings,
        "limitations": [
            "Text matches do not prove correct implementation.",
            "Missing matches do not prove that a practice is absent.",
            "Runtime behavior has not been verified.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(
        description="Inspect research code for reproducibility evidence."
    )

    parser.add_argument("repository")
    args = parser.parse_args()

    root = Path(args.repository).resolve()

    if not root.is_dir():
        parser.error("Repository directory does not exist.")

    results = inspect_experiment_evidence(root)

    print(json.dumps(results, indent=4))


if __name__ == "__main__":
    main()
