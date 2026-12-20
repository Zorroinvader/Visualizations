#!/usr/bin/env python3
"""
Holt den Inhalt von Gaias Datenbank nach mockup/db.js und die Gespräche nach mockup/live.js.

Liest nur: Die Datenbank läuft dabei in einer Nur-Lese-Transaktion. Die Dateien enthalten
echte Inhalte, sind nur für den eigenen Benutzer lesbar und stehen in .gitignore.
Private Einträge erscheinen ohne Inhalt, Zugangsdaten der Geräte gar nicht.
"""

import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SQL = r"""
BEGIN TRANSACTION READ ONLY;
WITH name AS (
  SELECT kind, key, CASE WHEN visibility = 'local' THEN 'privat' ELSE left(coalesce(
    nullif(data->>'title', ''), nullif(data->>'update', ''), nullif(data->>'habit', ''),
    nullif(data->>'description', ''), nullif(data->>'text', ''), nullif(data->>'context', ''), ''), 140) END AS title
  FROM record
), picked AS (
  SELECT * FROM (
    SELECT *, row_number() OVER (PARTITION BY device, action, detail ? 'key' ORDER BY id DESC) AS n FROM access_log
  ) a WHERE n <= CASE WHEN action IN ('inbox', 'planer') AND NOT detail ? 'key' THEN 1 ELSE 40 END
), entry AS (
  SELECT p.id, v.kind, v.key, coalesce(n.title, 'gelöscht') AS title,
    (SELECT r.ms FROM run_log r WHERE r.step = 'index' AND r.ok AND r.seq = v.seq LIMIT 1) AS index_ms,
    row_number() OVER (PARTITION BY p.id ORDER BY v.seq) AS n
  FROM picked p JOIN record_version v ON v.changed_at = p.at AND v.device = p.device
  LEFT JOIN name n ON n.kind = v.kind AND n.key = v.key
  WHERE p.action IN ('sync', 'notes')
)
SELECT json_build_object(
  'at', now(),
  'endpoints', (SELECT json_agg(e) FROM (
    SELECT device, action, detail ? 'key' AS decision, count(*) AS n, max(at) AS last FROM access_log GROUP BY 1, 2, 3) e),
  'requests', (SELECT json_agg(json_build_object(
      'id', p.id, 'at', p.at, 'device', p.device, 'action', p.action, 'detail', p.detail,
      'entries', (SELECT json_agg(json_build_object('kind', e.kind, 'title', e.title, 'ms', e.index_ms) ORDER BY e.n)
                  FROM entry e WHERE e.id = p.id AND e.n <= 12),
      'loaded', (SELECT json_agg(json_build_object('kind', split_part(l, '/', 1), 'title', coalesce(n.title, 'gelöscht')) ORDER BY o)
                 FROM jsonb_array_elements_text(p.detail->'loaded') WITH ORDINALITY x(l, o)
                 LEFT JOIN name n ON n.kind = split_part(l, '/', 1) AND n.key = substr(l, strpos(l, '/') + 1)),
      'target', (SELECT json_build_object('title', n.title, 'kind', r.data->>'kind') FROM record r
                 JOIN name n USING (kind, key) WHERE r.kind = 'proposal' AND r.key = p.detail->>'key')
    ) ORDER BY p.at DESC) FROM picked p),
  'runs', (SELECT json_agg(json_build_object('id', r.id, 'at', r.at, 'step', r.step, 'model', r.model, 'ms', r.ms,
      'ok', r.ok, 'detail', r.detail, 'title', n.title,
      'made', (SELECT json_agg(m.title) FROM name m WHERE m.kind = 'proposal' AND r.detail->'proposals' ? m.key)) ORDER BY r.id DESC)
    FROM (SELECT * FROM run_log WHERE step <> 'index' OR NOT ok ORDER BY id DESC LIMIT 60) r
    LEFT JOIN name n ON n.kind = r.kind AND n.key = r.key),
  'before', (SELECT json_agg(b ORDER BY b.at DESC) FROM (
    SELECT min(v.changed_at) AS at, coalesce(c.title, 'gelöscht') AS title, array_agg(DISTINCT n.title) AS made
    FROM record p JOIN record_version v ON v.kind = p.kind AND v.key = p.key
    JOIN name n ON n.kind = p.kind AND n.key = p.key
    LEFT JOIN name c ON c.kind = 'chat' AND c.key = p.data->>'chat_id'
    WHERE p.kind = 'proposal' AND NOT EXISTS (
      SELECT 1 FROM run_log r WHERE r.step = 'scan' AND r.key = p.data->>'chat_id')
    GROUP BY p.data->>'chat_id', c.title) b)
);
COMMIT;
"""


DATABASE = r"""
BEGIN TRANSACTION READ ONLY;
SELECT json_build_object(
  'at', now(),
  'size', pg_database_size(current_database()),
  'records', (SELECT json_agg(json_build_object('kind', kind, 'key', key, 'device', device, 'changed_at', changed_at,
      'visibility', visibility, 'seq', seq, 'data', CASE WHEN visibility = 'local' THEN '{"title": "privat"}' ELSE data END)
      ORDER BY changed_at DESC, seq DESC) FROM record),
  'versions', (SELECT json_agg(json_build_array(v.kind, v.key, v.device, v.changed_at) ORDER BY v.seq DESC)
      FROM record_version v JOIN record USING (kind, key)),
  'written', (SELECT json_agg(w) FROM (SELECT kind, device, count(*) AS n, max(changed_at) AS last
      FROM record_version GROUP BY 1, 2) w),
  'version_count', (SELECT count(*) FROM record_version),
  'chunks', (SELECT json_agg(json_build_array(kind, key, n, length(body)) ORDER BY seq DESC, n) FROM chunk),
  'devices', (SELECT json_agg(json_build_object('name', name, 'created_at', created_at, 'last_seen', last_seen)
      ORDER BY name) FROM device),
  'access', (SELECT json_agg(a ORDER BY a.id DESC) FROM access_log a),
  'runs', (SELECT json_agg(r ORDER BY r.id DESC) FROM run_log r)
);
COMMIT;
"""


NOTES = "~/Projects/sandbox/second-brain/eingang/claude-chats"
SSH = ["ssh", "-o", "BatchMode=yes", "second-brain"]
PLACES = {
    "mac": [sys.executable, "-", "~/.iris", NOTES],
    "win": [*SSH, "python3 - /mnt/c/Users/Zorro/.iris"],
    "wsl": [*SSH, "python3 - ~/.iris"],
}
MODELS = "docker exec iris-ollama ollama list | tail -n +2"
BACKUP = "date -Is -r ~/.config/second-brain/letztes-backup"


def run(command: list[str], given: str = "") -> str:
    answer = subprocess.run(command, input=given, capture_output=True, text=True, check=False)
    if answer.returncode:
        raise SystemExit(f"Keine Antwort von {command[0]}: {answer.stderr.strip()[:500]}")
    return answer.stdout


def fetch(sql: str) -> dict:
    return json.loads(run([*SSH, "docker exec -i iris-db psql -U iris -qAt -v ON_ERROR_STOP=1"], sql))


def places() -> dict:
    """What lies on each device, next to Gaia's database."""
    script = Path(__file__).with_name("places.py").read_text(encoding="utf-8")
    with ThreadPoolExecutor() as pool:
        devices = pool.map(lambda command: json.loads(run(command, script)), PLACES.values())
        models, backup = pool.map(lambda command: run([*SSH, command]), (MODELS, BACKUP))
        return {
            **dict(zip(PLACES, devices)),
            "models": [{"name": p[0], "size": f"{p[2]} {p[3]}"} for p in map(str.split, models.splitlines())],
            "backup": backup.strip(),
        }


def write(name: str, variable: str, data: dict) -> None:
    target = Path(__file__).parent / "mockup" / name
    target.unlink(missing_ok=True)
    with os.fdopen(os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as file:
        file.write(f"const {variable} = " + json.dumps(data, ensure_ascii=False) + "\n")


def main() -> None:
    with ThreadPoolExecutor() as pool:
        where, database, talks = pool.submit(places), pool.submit(fetch, DATABASE), pool.submit(fetch, SQL)
        database, talks = {**database.result(), "places": where.result()}, talks.result()
    write("db.js", "DB", database)
    write("live.js", "LIVE", talks)
    print(f"{len(database['records'])} Einträge, {len(talks['requests'])} Gespräche, Stand {database['at']}")


if __name__ == "__main__":
    main()
