# KittenTTS Web UI

A hypermodern Svelte 5 Single Page Application powered by a lightweight FastAPI backend utilizing the `KittenML/kitten-tts-mini-0.8` Text-to-Speech model.

## Features

- **Blazing Fast API**: Uses FastAPI to serve inference requests. The `KittenTTS` model is loaded into memory during startup for instant subsequent responses.
- **Modern Svelte 5 Client**: A smooth, aesthetic frontend interface built with Svelte 5 runes (`$state`, `$effect`).
- **No Disk I/O**: The server synthesizes and caches audio entirely in memory, returning raw byte streams (`audio/wav`) to the browser, which creates a temporary Object URL to play it back directly. No `.wav` files are ever saved on disk!
- **Dynamic Voice Selection**: Displays available voices in a beautiful glassmorphic card grid.

## Requirements

- Python 3.9+
- [uv](https://github.com/astral-sh/uv) (for blazing fast dependency resolution)
- Node.js 18+ (for frontend)

## Installation

### Backend

1. Install UV and setup the virtual environment, then install dependencies:
   ```bash
   uv venv
   source .venv/bin/activate
   uv pip install -r requirements.txt
   ```

2. Start the FastAPI server (it runs on port `8000` by default):
   ```bash
   uv run uvicorn api:app --port 8000
   ```

   *(Note: The first time you run this, `KittenTTS` will download the mini model weights from HuggingFace to your local cache.)*

### Frontend

1. Open a new terminal and navigate to the `frontend/` directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the Vite development server:
   ```bash
   npm run dev
   ```

4. App should be accessible in your browser at `http://localhost:5173`.

## Architecture Overview

- **`api.py`**: The FastAPI application serving REST endpoints (`/health`, `/voices`, `/generate`). Configured with `CORSMiddleware` out-of-the-box.
- **`frontend/src/App.svelte`**: The main Svelte component maintaining state for text inputs, voice selecting, fetch requests, and `HTMLAudioElement` playback buffering.
- **`frontend/src/app.css`**: The central dark-theme stylesheet implementing CSS variable-driven glassmorphism UI rules.
