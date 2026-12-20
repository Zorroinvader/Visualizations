#!/usr/bin/env python3
"""
Holt einen Auszug aus Gaias Protokollen nach mockup/live.js.

Liest nur: Die Datenbank läuft dabei in einer Nur-Lese-Transaktion. Die Datei enthält
echte Fragen und Titel, sie ist nur für den eigenen Benutzer lesbar und steht in .gitignore.
Private Einträge erscheinen ohne Titel.
"""

import json
import os
import subprocess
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


def main() -> None:
    answer = subprocess.run(
        ["ssh", "-o", "BatchMode=yes", "second-brain", "docker exec -i iris-db psql -U iris -qAt -v ON_ERROR_STOP=1"],
        input=SQL, capture_output=True, text=True, check=False,
    )
    if answer.returncode:
        raise SystemExit(f"Gaia hat nicht geantwortet: {answer.stderr.strip()[:500]}")
    data = json.loads(answer.stdout)
    target = Path(__file__).parent / "mockup" / "live.js"
    target.unlink(missing_ok=True)
    with os.fdopen(os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as file:
        file.write("const LIVE = " + json.dumps(data, ensure_ascii=False) + "\n")
    print(f"{len(data['requests'])} Anfragen und {len(data['runs'] or [])} eigene Schritte, Stand {data['at']}")


if __name__ == "__main__":
    main()
