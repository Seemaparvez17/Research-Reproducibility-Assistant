
from pathlib import Path
import argparse
import json

from scripts.audit_repository import inspect_repository
from scripts.inspect_experiment_evidence import (
    inspect_experiment_evidence,
)


def generate_report(repository: Path) -> dict:
    repository = repository.resolve()

    if not repository.is_dir():
        raise ValueError("Repository directory does not exist.")

    structure = inspect_repository(repository)
    evidence = inspect_experiment_evidence(repository)

    present = sum(
        item["status"] == "present"
        for item in structure.values()
    )

    missing = sum(
        item["status"] == "missing"
        for item in structure.values()
    )

    return {
        "repository": repository.name,
        "audit_type": "Preliminary reproducibility audit",
        "structural_audit": {
            "checks": structure,
            "summary": {
                "present": present,
                "missing": missing,
                "total": len(structure),
            },
        },
        "experiment_evidence_audit": evidence,
        "interpretation": {
            "status": "preliminary",
            "warning": (
                "Detected artifacts and text patterns are not proof "
                "of experimental reproducibility."
            ),
        },
    }


def main():
    parser = argparse.ArgumentParser(
        description="Generate a research reproducibility audit."
    )

    parser.add_argument(
        "repository",
        help="Path to the research repository"
    )

    parser.add_argument(
        "--output",
        default="reproducibility_report.json",
        help="Output JSON report path"
    )

    args = parser.parse_args()

    repository = Path(args.repository)

    report = generate_report(repository)

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    output.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print(f"Audit report generated: {output.resolve()}")


if __name__ == "__main__":
    main()
