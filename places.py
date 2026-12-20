"""
Was auf einem Gerät liegt: Anzahl, Größe und Stand je Art. Läuft auf dem Gerät selbst und liest nur.

Aufruf: python3 places.py <Ordner .iris> [<Ordner mit Chat-Notizen>]
Gibt nur Kennungen aus, keine Inhalte. "agreed" ist der Stand, auf den sich das Gerät zuletzt mit Gaia geeinigt hat.
"""

import json
import re
import sqlite3
import sys
from pathlib import Path

CHAT_ID = re.compile(r"^chat_id:\s*\"?([\w.-]+)", re.M)


def size(folder: Path) -> int:
    return sum(f.stat().st_size for f in folder.rglob("*") if f.is_file()) if folder.exists() else 0


def describe(root: Path, notes: Path | None) -> dict:
    found = {"path": str(root), "size": size(root / "data"), "agreed": {}, "last": None}
    state = root / "sync" / "state.db"
    if state.exists():
        connection = sqlite3.connect(f"file:{state}?mode=ro", uri=True, timeout=10)
        for kind, key, seq in connection.execute("SELECT kind, key, seq FROM agreed"):
            found["agreed"].setdefault(kind, {})[key] = seq
        connection.close()
    last = root / "sync" / "last.json"
    if last.exists():
        found["last"] = json.loads(last.read_text(encoding="utf-8"))["at"]
    if notes and notes.exists():
        files = [f for f in notes.glob("*.md") if not f.name.startswith("_")]
        found["notes"] = {"path": str(notes), "n": len(files), "size": sum(f.stat().st_size for f in files),
                          "ids": [m[1] for f in files if (m := CHAT_ID.search(f.read_text(encoding="utf-8")[:2000]))]}
    return found


if __name__ == "__main__":
    print(json.dumps(describe(Path(sys.argv[1]).expanduser(), Path(sys.argv[2]).expanduser() if sys.argv[2:] else None)))
