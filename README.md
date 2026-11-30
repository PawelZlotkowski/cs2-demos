# Round Reviewer clip labeller

You import a CS2 demo (Ancient or Anubis), pick a player, and the labeller records short clips of moments its detectors found. You watch each clip and say whether it was worth showing and what the player did right or wrong. Your notes improve the detectors and the coach.

This branch (`codex/labeller-recording`) is the labeller. The Studio app lives on the [`dev` branch](https://github.com/PawelZlotkowski/cs2-demos/tree/dev).

## 1. Get the current version

Open Docker Desktop first and wait until it is running. Then open PowerShell and run **one** of these.

**You already have the labeller** (installed with `git clone`). Export your notes first (menu option 6), then, in your labeller folder:

```powershell
git pull --ff-only; powershell -NoProfile -ExecutionPolicy Bypass -File .\labeler.ps1 update -StartRecorder
```

**You have it from a ZIP, or this is a new PC:**

```powershell
git clone --branch codex/labeller-recording --single-branch https://github.com/PawelZlotkowski/cs2-demos.git RoundReviewer; cd RoundReviewer; powershell -NoProfile -ExecutionPolicy Bypass -File .\labeler.ps1 update
```

ZIP version only: afterwards copy `labeler.env` from your old folder into the new `RoundReviewer` folder, double-click **Open labeller.cmd** there and choose **5** once. Your demos and notes are kept; they live in Docker, not in the folder.

The command downloads the code, builds it (a few minutes the first time) and opens the labeller at `http://127.0.0.1:8765`.

**Check it worked:** open `http://127.0.0.1:8765/api/config`. It must say `"version":"local-v1.3"`. If it shows an older version, run the command again.

A new PC also needs Steam, CS2 and CS Demo Manager set up for recording: follow [First installation on Windows](docs/LABELER-SETUP.md#first-installation-on-windows) once.

## 2. Label

1. Enter your labeller name. Use the same one every time.
2. Import a demo **you have not labelled before**. A demo prepared with the old version cannot be prepared again; the labeller will tell you, and your old notes stay.
3. Pick the player, leave **Automatically record all detected moments** on, press **Prepare player**.
4. Wait for clips. Keep Steam signed in and the PC awake while it records.
5. For each clip:
   - **Footage check**: right player, right moment, enough context? If not, pick the problem and describe it.
   - **Was this moment worth selecting for coaching?** A real event can still be a routine moment.
   - **What did you notice?** Write what happened and what you would tell the player. English or Polish.
   - Press **Save note and next clip**.

A detected moment is a candidate, not a proven mistake. Choose **Unsure** when you cannot tell.

## 3. Send your notes

Double-click **Open labeller.cmd**, choose **6 — Export my notes**, give a file path such as `C:\Users\You\Desktop\notes.json` and your labeller name. Send that file to Paweł.

## Every day after that

Double-click **Open labeller.cmd**:

| Option | What it does |
|---|---|
| 1 | Start the labeller and open the browser |
| 2 | Start recording queued clips |
| 5 | Update: download the newest version and rebuild |
| 6 | Export my notes |
| 8 | Back up everything to a ZIP |

## If something goes wrong

| Problem | What to do |
|---|---|
| "Docker is unavailable" | Open Docker Desktop, wait until it is running, try again |
| `git pull` fails | Send Paweł the message; your notes are untouched |
| Config still shows an old version | Run the update command again and refresh the browser |
| Clips never arrive | Choose option 2; check CS Demo Manager can record a short video by itself. Recorder log: `.local\portable-recorder.stderr.log` |
| CS2 plays the demo from the beginning at normal speed, on the wrong player, and no clip arrives | Your labeller folder is nested too deep. Update (section 1), or move the folder somewhere short such as `C:\RoundReviewer` |
| Error boxes titled "AfxHookSource2" when CS2 starts | HLAE is older than CS2. In CS Demo Manager's video settings, update HLAE. Until then press OK on each box |
| "New parser output differs from reviewed telemetry" | That demo was prepared with the old version. Label a different demo |

Full guide: [docs/LABELER-SETUP.md](docs/LABELER-SETUP.md). Po polsku: [docs/LABELER-FRIEND-INSTRUCTIONS.txt](docs/LABELER-FRIEND-INSTRUCTIONS.txt).
