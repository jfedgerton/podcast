# Podcast Foreign Influence Project

This repo contains the data collection + transcription pipeline for a project studying how (potential) foreign funding shocks relate to changes in right‑wing podcast discourse (issue selection, framing, tone). The workflow is:

**RSS feed → episode metadata JSON → audio download → Whisper transcripts → title/episode matching → analysis/diagnostics**

---

## Repository layout

Your project folder typically looks like:

```
podcast_project/
├── podcast_analysis/          # code lives here (scripts)
├── json_data/                 # episode metadata JSONs (RSS outputs)
├── transcripts/               # Whisper transcript outputs (one folder per show)
└── data/                      # optional (e.g., Podchaser episode id files)
    └── episodes/
        └── eps_pod_<pid>.json
```

Notes:

* Some scripts currently point to **Dropbox/Windows paths** and need path edits if you run on ROAR/Linux.
* There are two different “JSON directories” in the codebase: one under `~/data/russia/rss_data` and one under `../json_data`. Standardize these for sanity.

---

## Data artifacts

### 1) Episode metadata JSONs (`json_data/*.json` or `~/data/russia/rss_data/*.json`)

Each show JSON follows the schema:

```json
{
  "pod_title": "...",
  "pod_description": "...",
  "pod_id": 900101,
  "ep_id": [null, ...] or null,
  "episode_title": ["...", "..."],
  "episode_description": ["...", "..."],
  "episode_airdate": ["YYYY-MM-DD HH:MM:SS", "..."],
  "episode_audio_url": ["https://...mp3", "..."]
}
```

### 2) Transcripts (`transcripts/<show_slug>/*.txt`)

Whisper outputs one `.txt` per episode, named with show + index + title (depending on which transcription script you use).

---

## Scripts and what they do

### RSS scraping for treated shows (Megaphone-only, legacy/treated)

`scrape_russian_pod_data.py`

* Scrapes Megaphone feeds using `https://feeds.megaphone.fm/<identifier>` and exports JSONs to `~/data/russia/rss_data/` by default. 
* **Important:** this file currently contains mixed/experimental lines (e.g., a Crowder Megaphone line and references to RSS helper functions that are not defined in the file). Treat it as the treated-show Megaphone scraper + exporter, but expect to clean it up. 

### RSS scraping for control shows (generic RSS, recommended for controls)

`pull_control_group.py`

* Host-agnostic RSS scraper: works with Libsyn, Simplecast, Megaphone, etc., as long as you provide a valid RSS URL.
* Writes JSONs to `../json_data/<slug>.json` (relative to the script location). 

### Transcription on ROAR/HPC (parallel)

`pull_audio_data.py`

* Reads every `*.json` in `~/data/russia/rss_data`
* Downloads each MP3 and transcribes with Whisper (`small`)
* Writes transcripts to `~/data/russia/transcripts/<show_name>/`
* Uses multiprocessing + a random sleep per episode. 

### Transcription on local machine (sequential, Windows paths)

`repull_data.py`

* Local Windows-oriented transcription runner
* Filters shows via `target_shows` set (if you add controls, you must add them here or they’ll be skipped)
* Skips already-transcribed episodes
* Writes transcripts to a `transcripts/<show>/` structure under a Windows path. 

### Title ↔ transcript filename mapping

`match_titles.py`

* Matches transcript files to episode titles by episode index
* Outputs `episode_names.json` (mapping episode title → transcript filename or `"NA"`)
* Uses hard-coded Dropbox paths + a `target_shows` set you must update if you add new shows. 

### Quick diagnostic: Russia/Ukraine co-occurrence

`check_russia_ukr.py`

* Walks transcripts, finds sentences containing “russia” or “ukraine”, prints matches and top co-occurring words
* Uses NLTK punkt tokenizer and a hard-coded Windows transcript path. 

---

## Environment setup

### Python packages

At minimum you’ll need:

* `requests`
* `beautifulsoup4`
* `lxml` (**required** for `BeautifulSoup(..., "xml")`)
* `pandas`
* `nltk`
* `openai-whisper`
* `torch`, `torchaudio`, `torchvision` (for Whisper)
* `ffmpeg` (Whisper requires ffmpeg available on PATH)

Common install (inside a venv):

```bash
pip install --upgrade pip
pip install requests beautifulsoup4 lxml pandas nltk
pip install openai-whisper
pip install torch torchvision torchaudio
```

On ROAR, be sure you’re using a modern Python module (e.g., 3.11+) before creating the venv.

---

## Standard workflow

### Step 1 — Create/verify show JSONs (episode metadata)

#### Treated shows (Megaphone-hosted)

Run/repair `scrape_russian_pod_data.py` to output JSONs into your chosen RSS JSON directory. By default it exports to `~/data/russia/rss_data/`. 

#### Control shows (generic RSS feeds)

Edit `pull_control_group.py` and add your control show blocks in the `__main__` section. For example, after Crowder:

```python
howie_carr_radio = get_rss_episodes(
    rss_url="PUT_THE_CANONICAL_RSS_URL_HERE",
    pid=900102
)
save_podcast_json(howie_carr_radio, slug="howie_carr_radio")
```

Then run:

```bash
python pull_control_group.py
```

This creates `json_data/howie_carr_radio.json` (relative to the project root assumptions). 

**Sanity check every new feed:** open the RSS URL in a browser and confirm `<title>` matches the intended show.

---

### Step 2 — Transcribe audio (Whisper)

#### On ROAR/HPC

Use `pull_audio_data.py` after ensuring it points at the directory containing your JSONs (default: `~/data/russia/rss_data`). 

```bash
python pull_audio_data.py
```

#### On local Windows machine

Use `repull_data.py` (but update `json_dir` and `transcripts_dir` and add controls to `target_shows`). 

---

### Step 3 — Map episode titles to transcript filenames (optional but useful)

Run `match_titles.py` after updating its `json_dir`, `transcript_dir`, and `target_shows`. Output is `episode_names.json`. 

---

### Step 4 — Diagnostics / quick checks (optional)

Run `check_russia_ukr.py` after updating `root_dir` to your transcripts folder. 

---

## Adding new shows

### For generic RSS (recommended)

* Add a new block to `pull_control_group.py` with:

  * the canonical RSS URL
  * a unique `pid` (for controls, use a separate number range like `9001xx`)
  * a `slug` matching your folder/filename conventions


### For transcription

* If using `repull_data.py`, add the show slug to `target_shows`, otherwise it won’t run. 
* If using `pull_audio_data.py`, it will process any JSON in its `json_dir` automatically. 

### For title matching

* Add the slug to `target_shows` in `match_titles.py`. 

---
