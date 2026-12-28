"""Run from the repository root on an authorized workstation. No network."""

from argparse import ArgumentParser
from pathlib import Path

from ..pairs import exclusive
from .audit import study
from .opportunities import opportunities
from .scorecard import export


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument(
        "--public-only",
        action="store_true",
        help="Use only scopes44 from this checkout",
    )
    args = parser.parse_args()
    root = Path("artifacts/vee-ground").resolve()
    target = args.directory.resolve()
    if target.parent != root:
        parser.error("Use a new directory immediately below artifacts/vee-ground")
    metrics, traces = opportunities()
    if args.public_only:
        target.mkdir(parents=True, exist_ok=False)
    else:
        result = study()
        card = export(result)
        target.mkdir(parents=True, exist_ok=False)
        exclusive(target / "summary.json", result)
        exclusive(target / "scorecard.json", card)
    exclusive(target / "opportunities.json", {"summary": metrics, "traces": traces})
    print(metrics["cohort"], "observations", len(traces), "new_calls", 0)


if __name__ == "__main__":
    main()
