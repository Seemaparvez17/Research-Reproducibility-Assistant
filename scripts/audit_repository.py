
from pathlib import Path
import json
import argparse


CHECKS = {
    "documentation": {
        "description": "Research documentation",
        "patterns": ["README.md", "README.rst"],
    },
    "dependencies": {
        "description": "Dependency documentation",
        "patterns": [
            "requirements.txt",
            "pyproject.toml",
            "environment.yml",
            "Pipfile",
        ],
    },
    "containerization": {
        "description": "Environment specification",
        "patterns": ["Dockerfile", "docker-compose.yml"],
    },
    "testing": {
        "description": "Automated tests",
        "patterns": ["tests", "test"],
    },
    "experiment_configuration": {
        "description": "Experiment configurations",
        "patterns": ["configs", "config", "configuration"],
    },
    "notebooks": {
        "description": "Research notebooks",
        "patterns": ["notebooks", "notebook"],
    },
    "continuous_integration": {
        "description": "Continuous integration",
        "patterns": [".github/workflows"],
    },
    "dataset_documentation": {
        "description": "Dataset documentation",
        "patterns": ["DATASET.md", "data/README.md"],
    },
}


def inspect_repository(root: Path) -> dict:
    findings = {}

    for check_name, check in CHECKS.items():
        matches = []

        for pattern in check["patterns"]:
            candidate = root / pattern

            if candidate.exists():
                matches.append(str(candidate.relative_to(root)))

        findings[check_name] = {
            "description": check["description"],
            "status": "present" if matches else "missing",
            "evidence": matches,
        }

    return findings


def main():
    parser = argparse.ArgumentParser(
        description="Audit a research repository for reproducibility artifacts."
    )

    parser.add_argument(
        "repository",
        help="Path to the research repository"
    )

    args = parser.parse_args()
    root = Path(args.repository).resolve()

    if not root.is_dir():
        parser.error("Repository path does not exist or is not a directory.")

    results = inspect_repository(root)

    report = {
        "repository": root.name,
        "audit_type": "Structural reproducibility audit",
        "checks": results,
        "summary": {
            "present": sum(
                item["status"] == "present"
                for item in results.values()
            ),
            "missing": sum(
                item["status"] == "missing"
                for item in results.values()
            ),
            "total": len(results),
        },
    }

    print(json.dumps(report, indent=4))


if __name__ == "__main__":
    main()
