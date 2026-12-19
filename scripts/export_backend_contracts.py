"""Export the application and same-origin contracts; never modify ENG03 v4.4."""

import json
from pathlib import Path

from backend.app.main import create_app
from backend.app.storage.db import engine


def main():
    root = Path(__file__).resolve().parents[1]
    app = create_app(engine(test=True), test=True)
    folder = root / "specs/backend/009-backend-foundation/contracts"
    for name, document in (
        ("backend.openapi.json", app.openapi()),
        ("web.openapi.json", app.state.web_openapi),
    ):
        (folder / name).write_text(
            json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
        )
        print(name, len(document["paths"]), "paths")


if __name__ == "__main__":
    main()
