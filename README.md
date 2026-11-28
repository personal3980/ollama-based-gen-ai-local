# Local Ollama Chat

A Python chat app with a **Streamlit frontend** and a separate **FastAPI backend**, powered by local Ollama **qwen3.5:0.8b**.

## Requirements

- Python 3.11 or newer
- [Ollama](https://ollama.com/download)

Run the commands below from the project folder.

## 1. Set up Python

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows Command Prompt (cmd.exe):**

```bat
py -m venv .venv
.venv\Scripts\activate.bat
```

Install dependencies after activating the environment:

```bash
python -m pip install -r requirements.txt
```

## 2. Set up Ollama

Open the Ollama app, or run this in a separate terminal:

```bash
ollama serve
```

If Ollama is already running, skip this command. Then download the model:

```bash
ollama pull qwen3.5:0.8b
```

## 3. Start the backend

In the project folder, activate `.venv` and run:

```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

## 4. Start the frontend

Open another terminal in the project folder. Activate the same environment:

- **macOS / Linux:** `source .venv/bin/activate`
- **Windows Command Prompt:** `.venv\Scripts\activate.bat`

Then run:

```bash
python -m streamlit run frontend/app.py --server.address 127.0.0.1 --server.port 8501
```

Open [http://localhost:8501](http://localhost:8501) to chat. Keep Ollama and both terminals running. Press `Ctrl+C` to stop a service.

Use **New chat** to clear the conversation. Chat history is temporary and is not saved to disk.

## Project structure

```text
backend/main.py      # FastAPI backend and Ollama connection
frontend/app.py      # Streamlit chat interface
tests/               # Backend tests
requirements.txt     # Dependencies
```

## Run tests

With `.venv` activated:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```
