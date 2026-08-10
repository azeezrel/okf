# OKF Enterprise Demo

A Flask-based knowledge assistant demo that uses an OKF-style markdown knowledge base, local model support, and a simple admin-driven note workflow.

## Overview

This repository implements a lightweight enterprise demo for a knowledge agent. It can:
- load and search markdown notes from the `notes/` folder
- answer user questions from matched note content
- store conversation history in memory
- export conversations as Markdown or JSON
- support both mocked/local LLM behavior and optional external API integration
- manage knowledge notes via a web admin UI

## Key Features

- Knowledge base backed by markdown notes containing YAML frontmatter
- Note CRUD API for create, read, update, delete operations
- Search-based retrieval of top note results for question answering
- Local model support via `ollama` and GGUF model files
- Conversation export and file download support
- Suggestion endpoint for quick question prompts
- HTML UI templates for app and admin interactions

## Repository Structure

- `app.py` - main Flask application and HTTP routes
- `config.py` - environment-based configuration defaults
- `knowledge_base.py` - note loading, parsing, search, and CRUD logic
- `llm_service.py` - local/mock LLM response generation and prompt handling
- `requirements.txt` - Python dependencies
- `notes/` - store markdown knowledge notes
- `exports/` - generated conversation exports
- `templates/` - Flask HTML templates
- `static/` - static assets for the frontend
- `test_api.py` - simple integration test script
- `.env.example` - example environment variables

## Requirements

- Python 3.11+ recommended
- `pip` package manager
- Optional: `ollama` Python package for local model support
- Optional: an OpenAI API key for external model integration

## Setup

1. Clone or open the repository:
   ```powershell
   cd C:\Users\Adminstrator\okf-enterprise-demo
   ```
2. Create and activate a virtual environment:
   ```powershell
   python -m venv venv
   .\venv\Scripts\activate
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Copy the example environment file:
   ```powershell
   copy .env.example .env
   ```
5. Edit `.env` to configure keys and model paths.

## Environment Variables

Update `.env` with your values.

- `OPENAI_API_KEY` - optional OpenAI API key
- `ANTHROPIC_API_KEY` - optional Anthropic Claude key
- `LOCAL_MODEL_PATH` - optional GGUF model path for local LLM usage
- `SECRET_KEY` - Flask session secret
- `HOST` - host for Flask app (default `0.0.0.0`)
- `PORT` - port for Flask app (default `5000`)
- `DEBUG` - enable Flask debug mode (`True` or `False`)
- `DEFAULT_MODEL` - model used by default in requests (example: `mock` or `local`)

## Running the App

Start the application with:
```powershell
python app.py
```

Then browse to:
- App: `http://localhost:5000`
- Admin UI: `http://localhost:5000/admin`

## Local Model Support

The project includes local LLM inference support through `ollama`.

To use local mode:
1. Install `ollama` and configure it in your Python environment.
2. Set `LOCAL_MODEL_PATH` in `.env` to a valid GGUF model file.
3. Set `DEFAULT_MODEL=local` or pass `model: local` in the API request.

If `ollama` is unavailable, the app falls back to a mock response behavior.

## API Endpoints

### Notes
- `GET /api/notes` - list notes, optional `tags` query parameter
- `GET /api/notes/<note_id>` - retrieve a single note
- `POST /api/notes` - create a note
- `PUT /api/notes/<note_id>` - update a note
- `DELETE /api/notes/<note_id>` - delete a note

### Assistant
- `POST /api/ask` - ask a question and receive an answer
  - request body:
    - `question` (string)
    - `conversation_id` (optional)
    - `model` (optional, e.g. `mock` or `local`)
    - `temperature` (optional float)

### Suggestions
- `GET /api/suggestions` - returns suggested questions based on notes

### Conversation Export
- `POST /api/export` - exports a conversation as Markdown or JSON
  - request body:
    - `conversation_id`
    - `format` (`markdown` or `json`)
- `GET /api/download/<filename>` - download exported file

### Conversations
- `GET /api/conversations` - list saved conversation metadata

## Notes & Recommendations

- The application stores conversation state in memory, so restarting the server clears active history.
- For production use, replace the in-memory store with Redis, a database, or persistent storage.
- Ensure `SECRET_KEY` is changed before deploying publicly.
- Keep note files in `notes/` using YAML frontmatter and markdown body content.

## Running Tests

A simple API test script is provided:
```powershell
python test_api.py
```

This script exercises the `/api/ask` endpoint in both `mock` and `local` modes.

## Example Note Format

Notes must use the OKF-style YAML frontmatter format:

```markdown
---
id: note-1
title: Onboarding Guide
type: note
tags:
  - onboarding
  - setup
---

Your note body goes here.
```

## License

This project has no license file included. Add one if you plan to share or publish the code.
