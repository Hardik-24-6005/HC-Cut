<p align="center">
  <img src="public/brand/logo.svg" alt="HC-Cut" height="72">
</p>

<p align="center">
  <b>Long videos and live streams in. Captioned vertical shorts out.</b><br>
  Self-hosted AI clipping for YouTube, Twitch and Kick. Your machine, your AI key, your clips.
</p>

<p align="center">
  <img src="public/brand/demo-bounce.jpg" alt="Bounce caption style" width="180">
  <img src="public/brand/demo-hype.jpg" alt="Hype caption style" width="180">
  <img src="public/brand/demo-clean.jpg" alt="Clean caption style" width="180">
</p>

---

## Contents

- [What HC-Cut does](#what-hc-cut-does)
- [Get it running](#get-it-running)
- [Pick an AI service](#pick-an-ai-service)
- [Configuration](#configuration)
- [Project layout](#project-layout)
- [YouTube batch uploader](#youtube-batch-uploader)
- [Running on a server](#running-on-a-server)
- [Tests and code style](#tests-and-code-style)
- [Security notes](#security-notes)
- [License](#license)

## What HC-Cut does

| | |
|---|---|
| **Finds the moments** | Transcribes the audio on your own machine, then asks an AI which stretches would stop a stranger scrolling. With no AI key it falls back to loudness. |
| **Cuts to 9:16** | Full-frame with a blurred fill, zoomed, centre-cropped, or a gameplay layout that keeps the streamer's webcam in a corner. |
| **Captions every word** | Three burned-in styles (Bounce, Hype, Clean), a hook title on top, and highlighted keywords. Hindi and Urdu can be written in Roman letters. |
| **Clips live streams** | Records a stream into a rolling buffer and clips while it is still running, using loudness, chat activity and the transcript. |
| **Creator workspaces** | Channels, clip settings, posting rules and an activity log per creator. |
| **Posts for you** | Connect YouTube, Instagram and TikTok, then queue or auto-post with spacing and daily caps. |
| **Runs anywhere** | One person on a laptop with no sign-in, or many people on a server with accounts and an admin dashboard. |

## Get it running

**You need:** Python 3.10+ and `ffmpeg`.

| System | Install ffmpeg |
|---|---|
| macOS | `brew install ffmpeg` |
| Windows | `winget install Gyan.FFmpeg` |
| Linux | `sudo apt install ffmpeg` |

Pick a short folder that will not move or get cleaned up, for example `~/hccut` (macOS/Linux) or `C:\hccut`
(Windows). Very deep folders on Windows stop the speech model from loading (the 260-character path limit).

```bash
git clone https://github.com/Hardik-24-6005/HC-Cut.git ~/hccut
cd ~/hccut
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m hccut.app
```

Open **http://127.0.0.1:8765**. On your own computer there is no sign-in; the dashboard opens straight away.
The first start downloads the speech model once (about 480 MB).

Then go to **Settings → AI**, choose a service, paste your key and press **Save and test**.

## Pick an AI service

HC-Cut needs a chat model that can answer in JSON. Set it in the dashboard (**Settings → AI → Find models**) or in
`.env`; what you save in the dashboard wins.

```ini
HCCUT_AI_PROVIDER=gemini
HCCUT_AI_MODELS=gemini-2.5-flash
HCCUT_AI_KEY=your-key-here
```

| `HCCUT_AI_PROVIDER` | Service | Get a key |
|---|---|---|
| `gemini` | Google Gemini | https://aistudio.google.com/apikey |
| `openai` | OpenAI | https://platform.openai.com/api-keys |
| `anthropic` | Claude | https://console.anthropic.com |
| `xai` | Grok | https://console.x.ai |
| `groq` | Groq | https://console.groq.com/keys |
| `openrouter` | OpenRouter | https://openrouter.ai/keys |
| `ollama` | A local model, no key | https://ollama.com |
| `custom` | Any OpenAI-compatible endpoint (also set `HCCUT_AI_BASE_URL`) | |

Tips:

- `HCCUT_AI_MODELS` takes a comma-separated list; later ids are used as fallbacks.
- A fast, cheap model is the right choice: an hour of video takes about four requests.
- Speech-to-text never uses the AI service. Audio stays on your machine.
- The **AI usage** page shows requests and tokens per video.

## Configuration

All settings are environment variables, usually in a `.env` file in the project folder.
[`.env.example`](.env.example) documents every one of them. The ones you will reach for first:

| Variable | Purpose |
|---|---|
| `HCCUT_AI_PROVIDER` / `HCCUT_AI_MODELS` / `HCCUT_AI_KEY` | The AI that picks clips and writes titles |
| `HCCUT_ACCOUNTS` | `1` turns on sign-in. Required on any server others can reach |
| `HCCUT_DATA` | Where videos, clips and the database live (default `./data`) |
| `HCCUT_PORT` / `HCCUT_HOST` | Address to listen on (default `127.0.0.1:8765`) |
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | Optional Google sign-in and YouTube connection |
| `HCCUT_SMTP_*` / `HCCUT_MAIL_FROM` | Optional confirmation and password-reset emails |
| `HCCUT_UPDATE_CHECK` | `0` turns off the new-version check against this repository |

The data folder can also be moved from **Settings → Storage**. `.env`, `secrets/` and `data/` are git-ignored; keep
keys there and never in code.

**Admins** (only when `HCCUT_ACCOUNTS=1`): roles are set from the command line on the server, never from the web.

```bash
python -m hccut.admin grant you@example.com     # also: revoke, list
```

The admin dashboard is at `/admin` and returns "not found" to everyone else.

## Project layout

```
hccut/            the server package (FastAPI)
public/           pages and static assets: plain HTML, CSS and JS, no build step
  brand/          logo, favicon and demo clips
tests/            end-to-end and unit checks, run against a throwaway copy
deploy/           Caddy, nginx, Traefik and GPU speech-worker setups
youtube_uploader/ optional browser automation for uploading to YouTube Studio
```

| Module | Responsibility |
|---|---|
| `hccut/app.py` | Web routes and the request gate (identity, limits, headers) |
| `hccut/config.py` | Every setting, read from the environment |
| `hccut/llm.py` | The only code that talks to an AI service; add providers here |
| `hccut/picker.py` | Prompts: picking clips, live judging, hooks, titles, caption fixes |
| `hccut/pipeline.py` | Video pipeline and the fair per-user queue |
| `hccut/livecut.py` | Live stream recording and clipping |
| `hccut/speech.py`, `hccut/speech_worker.py` | Speech-to-text, locally or on a GPU machine |
| `hccut/cutter.py` | Cutting, layouts and burned-in captions (ffmpeg + Pillow) |
| `hccut/ingest.py` | Downloads (yt-dlp), probing, audio extraction, loudness |
| `hccut/camfind.py` | Finds the streamer's webcam in gameplay footage |
| `hccut/adbreaks.py` | Detects ad breaks and frozen screens |
| `hccut/gamedetect.py` | Works out which game a stream is playing |
| `hccut/romanizer.py` | Hindi/Urdu to Roman letters for captions |
| `hccut/publisher.py`, `hccut/socials.py` | Post queue and connected social accounts |
| `hccut/workspaces.py`, `hccut/channel_info.py` | Creator workspaces and channel profiles |
| `hccut/sysload.py` | CPU, memory and disk measurement that gates new work |
| `hccut/datadir.py` | The data folder: free space, opening and moving it |
| `hccut/auth.py`, `hccut/purge.py`, `hccut/admin.py` | Sign-in, deletion, admin tools |
| `hccut/inbox.py`, `hccut/pushalerts.py`, `hccut/emailer.py` | In-app notifications, Discord/Telegram alerts, email |
| `hccut/tokenlog.py` | Record of AI calls and tokens |
| `hccut/version_check.py` | New-version notice |
| `hccut/db.py` | Tables (SQLAlchemy Core; SQLite locally, PostgreSQL on a server) |

[AGENTS.md](AGENTS.md) has the house rules for contributors and AI coding assistants, and
[GAMING.md](GAMING.md) explains how game streams are handled.

## YouTube batch uploader

`youtube_uploader/` drives YouTube Studio in a real Chrome window: select clips in the dashboard, press
**YouTube Upload**, and each clip is uploaded with its title, description, thumbnail and playlist. See
[youtube_uploader/README.md](youtube_uploader/README.md). Your browser login is stored in
`youtube_uploader/chrome_profile/`, which is git-ignored and must never be committed.

## Running on a server

[DEPLOY.md](DEPLOY.md) covers a single Linux server with Docker: the app, PostgreSQL and Caddy for HTTPS, plus
nginx/Traefik setups, Cloudflare, and an optional GPU machine for speech-to-text.

```bash
cp .env.example .env     # fill in the AI lines, HCCUT_DOMAIN and POSTGRES_PASSWORD
docker compose up -d --build
```

Updating: `git pull && pip install -r requirements.txt` and restart (Docker: `git pull && docker compose up -d --build`).
Your `.env`, keys and clips are untouched.

## Tests and code style

```bash
python tests/run.py
```

This starts a copy of the app on a spare port with an empty temporary data folder, runs every check against it
and removes it afterwards. No keys are needed and real data is never touched.

Code is formatted with [Ruff](https://docs.astral.sh/ruff/) (Python, settings in `ruff.toml`) and
[Prettier](https://prettier.io/) (HTML/JS, settings in `.prettierrc.json`):

```bash
ruff format hccut tests
npx prettier --write "public/*.{html,js}"
```

## Security notes

- With sign-in off, HC-Cut listens on `127.0.0.1` only, refuses cross-site changes and answers only to its own
  address. Turn accounts on before exposing it to a network.
- Passwords are salted scrypt hashes; sessions are random tokens stored hashed, in HTTP-only cookies.
- Every route takes the user from the session, never from the request, so people only reach their own data.
- Only known video sites are fetched, and text from videos is treated as untrusted data in AI prompts.
- Please report security problems privately via GitHub security advisories rather than public issues.

**Use it responsibly:** clip videos you own or have permission to use, and follow the terms of the platforms you
download from and post to.

## License

MIT, see [LICENSE](LICENSE). Caption fonts in `hccut/fonts/` (Anton, Archivo Black, Poppins) are under the SIL Open
Font License; their licence texts are in the same folder.
