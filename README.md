# Visualizations

An interactive map of a personal AI memory: where the data lies, how it is connected and which assistant works with it. It makes a system visible that is otherwise spread across a Mac, a Windows PC, WSL and a PostgreSQL database.

Gaia is the central database with search, IRIS is the client that connects AI assistants to it.

## Views

| View | Question it answers |
|---|---|
| **Wo liegt was** | What is stored on each device, and are the copies identical? |
| **Wie hängt es zusammen** | Which kinds of entries exist, and how do they relate? |
| **Wer fragt wen** | What happens step by step when an assistant asks for something? |

Hovering over an area shows where its data flows. Clicking opens the entries and the places each one is stored. The interface is in German.

## How it works

```
Mac ─────────────┐
Windows and WSL ─┼─► snapshot.py ──► mockup/db.js, mockup/live.js ──► mockup/index.html
Gaia database ───┘   (read-only)       (local only, never committed)
```

- `snapshot.py` reads all sources in parallel over SSH. The database query runs in a read-only transaction.
- `places.py` runs on each device and reports which version of every entry it holds.
- The page is plain HTML and JavaScript. It needs no server and no build step.

## Usage

The snapshot is tailored to my own setup: it expects an SSH host named `second-brain` with Gaia running in Docker. Without data, the page only shows a notice.

```bash
python3 snapshot.py       # fetch the current state
open mockup/index.html
```

## Privacy

`db.js` and `live.js` contain real content. They are excluded in `.gitignore` and readable only by the current user. Entries marked as private appear without their content, and device credentials are never exported.

## Good to know

- "Identical to Gaia" compares version numbers from the last sync. Later changes on a device only count after the next one.
- The request flows are drawn from the program code, not measured. If the order changes there, `WAY` in `mockup/index.html` has to be updated.

## License

No license has been chosen yet. You are welcome to read the code; please ask before reusing it.
