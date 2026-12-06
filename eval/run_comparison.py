"""Run the full coach model comparison: every model in eval/models.json on every analysed match.

Stop the app first: it holds the GPU and writes the same database. From the repo root:

    apps/api/.venv/Scripts/python -m eval.run_comparison
    apps/api/.venv/Scripts/python -m eval.run_comparison --only no-model,gemma-4-26b-a4b --matches match-a match-b

For each model it starts llama-server on port 8090 with the app's settings (16k context,
4 GB of VRAM left for CS2 recording), runs every job the app gives the model on each match
(selection, moment texts, summary, wrap-up, any round, a bookmarked window, Studio Ask) and,
on the first match, the Coach page jobs (questions over all matches, how-to, plan), then
stops the server and moves on. A model whose GGUF is missing is skipped (its
download is printed) and a model that fails to start is recorded and skipped. Results go
to eval/results/comparison-<date>/<label>/<match>.json; a file that already exists is
kept, so running the same command again resumes. At the end it writes comparison.md,
blind-sheet.csv and blind-key.json there. Data is the app's (.local/data), and knowledge
search is hybrid when apps/api/.env names the embedding model, as in the app.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import date
from pathlib import Path
from typing import Any

from eval import compare_models
from tools.local_app import ensure_embedder, reachable, serving, wait_for

ROOT = Path(__file__).resolve().parents[1]
PORT = 8090
MODELS_FILE = Path(__file__).with_name("models.json")


def use_app_data() -> None:
    """The app's settings and data, as tools/local_app.py starts it; must run before app.core.config is imported."""
    runtime = ROOT / ".local" / "data"
    os.environ.setdefault("RR_ENV_FILE", str(ROOT / "apps" / "api" / ".env"))
    for name, sub in {"DATA": "", "UPLOAD": "uploads", "WORK": "work", "MATCHES": "matches", "TRACES": "traces",
                      "LABELS": "labels", "DATASET": "dataset"}.items():
        os.environ.setdefault(f"RR_{name}_DIR", str(runtime / sub))
    os.environ.setdefault("RR_AUTH_ENABLED", "false")
    os.environ.setdefault("RR_LOAD_SAVED_SETTINGS", "false")


def plan(models: list[dict[str, Any]], only: set[str] | None, models_dir: Path) -> list[tuple[dict[str, Any], Path | None, str]]:
    """(entry, GGUF path, status) per model: 'run', or 'missing' when its file is not on disk."""
    out = []
    for m in models:
        if only and m["label"] not in only:
            continue
        if m.get("file") is None:
            out.append((m, None, "run"))
            continue
        path = Path(m["file"]) if Path(m["file"]).is_absolute() else models_dir / m["file"]
        out.append((m, path, "run" if path.is_file() else "missing"))
    return out


def analysed_matches() -> list[str]:
    from app.repositories.matches import repo

    ids = []
    for mid in repo.list_ids():
        pid = ((repo.get(mid) or {}).get("match") or {}).get("selectedPlayerId")
        if pid and repo.analysis.has_analysis(mid, pid):
            ids.append(mid)
    return ids


def start_server(server: Path, model: dict[str, Any], path: Path, log: Path) -> subprocess.Popen | None:
    # The app's own settings (tools/local_app.py ensure_model): 16k context and 4 GB of VRAM kept free for CS2
    # recording, so a model that does not fit beside it runs partly on the CPU here too, at the app's speed
    command = [str(server), "-m", str(path), "--alias", model["label"], "--jinja", "-c", str(model.get("ctx", 16384)),
               "-ctk", "q8_0", "-ctv", "q8_0", "--fit-target", "4096", "--host", "127.0.0.1", "--port", str(PORT),
               *model.get("args", [])]
    with log.open("w", encoding="utf-8") as fh:
        proc = subprocess.Popen(command, stdout=fh, stderr=subprocess.STDOUT)
    url = f"http://127.0.0.1:{PORT}/v1/models"
    wait_for(lambda: proc.poll() is not None or serving(url), 600)
    if proc.poll() is None and serving(url):
        return proc
    stop_server(proc)
    return None


def stop_server(proc: subprocess.Popen) -> None:
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(60)
        except subprocess.TimeoutExpired:
            proc.kill()
    time.sleep(5)  # let the driver hand the VRAM back before the next model loads


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--matches", nargs="+", help="Match ids (default: every match with an analysed player)")
    parser.add_argument("--only", help="Comma-separated labels from models.json")
    parser.add_argument("--langs", default="en,pl")
    parser.add_argument("--repeat", type=int, default=2, help="Gemma and gpt-oss sample at temperature 1.0, so 2+ repeats")
    parser.add_argument("--items", type=int, default=10, help="Questions in the blind rating sheet")
    parser.add_argument("--out", help="Default eval/results/comparison-<date>")
    args = parser.parse_args(argv)

    use_app_data()
    from dotenv import dotenv_values

    from app.core.config import settings

    env = {**dotenv_values(ROOT / "apps" / "api" / ".env"), **os.environ}
    server = Path(env.get("RR_LLAMA_SERVER") or Path.home() / "llama.cpp" / "llama-server.exe")
    models_dir = Path(env.get("RR_MODELS_DIR") or Path.home() / "models")
    out_dir = Path(args.out) if args.out else compare_models.RESULTS_DIR / f"comparison-{date.today():%Y-%m-%d}"
    out_dir.mkdir(parents=True, exist_ok=True)

    if reachable("127.0.0.1", 8003):  # tools/local_app.py's API port
        sys.exit("The app is running (port 8003). Stop it first: it writes the same database.")
    for url in (settings.llm_base_url, f"http://127.0.0.1:{PORT}/v1"):
        if serving(url.rstrip("/") + "/models"):
            sys.exit(f"A model is already running at {url}. Stop the app and its model first (Stop-Process -Name llama-server).")
    if not server.is_file():
        sys.exit(f"llama-server not found at {server}; set RR_LLAMA_SERVER in apps/api/.env.")
    logs = ROOT / ".local" / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    settings.embed_url = ensure_embedder(logs)  # hybrid search, as in the app; None stays keyword-only

    models = json.loads(MODELS_FILE.read_text(encoding="utf-8"))["models"]
    only = set(args.only.split(",")) if args.only else None
    matches = args.matches or analysed_matches()
    if not matches:
        sys.exit("No match has an analysed player. Process a demo in the app first.")
    print(f"{len(matches)} matches: {', '.join(matches)}", flush=True)

    status: dict[str, str] = {}
    for model, path, state in plan(models, only, models_dir):
        label = model["label"]
        if state == "missing":
            status[label] = f"skipped: {path} missing"
            print(f"\n{label}: {path.name} is not in {models_dir}. Download {model['source']} / {model['file']} "
                  f"({model.get('sizeGB', '?')} GB) to run it.", flush=True)
            continue
        todo = [m for m in matches if not (out_dir / label / f"{m}.json").exists()]
        if not todo:
            status[label] = "done earlier"
            continue
        proc = None
        if path is not None:
            print(f"\n{label}: starting llama-server...", flush=True)
            proc = start_server(server, model, path, out_dir / f"{label}.llama.log")
            if proc is None:
                status[label] = f"failed to start, see {out_dir / f'{label}.llama.log'}"
                print(f"{label}: {status[label]}", flush=True)
                continue
        failed = []
        try:
            for mid in todo:
                print(f"\n{label} on {mid}", flush=True)
                run_args = argparse.Namespace(
                    match_id=mid, player=None, label=label, baseline=path is None, langs=args.langs, repeat=args.repeat,
                    player_jobs=mid == matches[0],  # the Coach page jobs cover every match, so once per model
                    base_url=f"http://127.0.0.1:{PORT}/v1", model=label, sampling=model.get("sampling"),
                    out=str(out_dir / label / f"{mid}.json"),
                )
                try:
                    compare_models.run(run_args)
                except (SystemExit, Exception) as exc:  # a bad match or a crashed server must not end a night's run
                    failed.append(f"{mid}: {exc!r}")
                    print(f"{label} on {mid} failed: {exc!r}", flush=True)
        finally:
            if proc is not None:
                stop_server(proc)
        status[label] = "ok" if not failed else "failed on " + "; ".join(failed)

    (out_dir / "status.json").write_text(json.dumps(status, indent=2), encoding="utf-8")
    print("\n" + "\n".join(f"{k}: {v}" for k, v in status.items()))
    results = sorted(str(p) for p in out_dir.glob("*/*.json"))
    if not results:
        sys.exit("No results to report.")
    order = [m["label"] for m in models]  # columns in models.json order
    results.sort(key=lambda p: order.index(Path(p).parent.name) if Path(p).parent.name in order else len(order))
    compare_models.report(argparse.Namespace(results=results, out=str(out_dir / "comparison.md")))
    compare_models.blind(argparse.Namespace(results=results, out_dir=str(out_dir), items=args.items, seed=1))


if __name__ == "__main__":
    main()
