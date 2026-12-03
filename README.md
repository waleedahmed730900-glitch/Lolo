# LOLO — Pakistani Emotional Drama Story & Script Maker

LOLO is a Streamlit-based creative studio for developing original Pakistani drama stories, characters, scene outlines and production scripts. It runs in a browser on PC and iPad.

## Run on a hosted Python workspace
1. Install dependencies: `pip install -r requirements.txt`
2. Run: `streamlit run main.py`
3. For live AI generation, add `OPENAI_API_KEY` in the host's secrets/environment settings. Without it, LOLO runs in demo mode.

## Run on PC
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run main.py
```

## iPad
A normal iPad browser cannot run a Python server by itself. Deploy this repository to a Streamlit-compatible Python host, then open its web app URL in Safari.

## Features
- Original Pakistani drama story generation
- Family, social, romance, betrayal, suspense and inspirational genres
- Roman Urdu, Urdu and English output
- Character profiles and scene-by-scene scripts
- Adjustable duration and scene count
- SQLite story library
- Markdown downloads
- Demo mode without an API key

## Secrets
Set `OPENAI_API_KEY` using your host's secret manager. Never commit a real API key or `.env` file.
