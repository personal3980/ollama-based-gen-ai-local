# Local Ollama Chat

Chat with **qwen3.5:0.8b** running locally through Ollama. The application has a **Streamlit frontend** and a separate **FastAPI backend**.

```text
Browser → Streamlit (8501) → FastAPI (8000) → Ollama (11434)
```

## Prerequisites

- Python 3.11 or newer; Python 3.12 or 3.13 is recommended.
- [Ollama](https://ollama.com/download) installed on your computer.
- Internet access for installing dependencies and downloading the model. Chat runs locally once these are installed.

Run all project commands from the repository root, where `requirements.txt` is located. On Windows, use **Command Prompt (cmd.exe)** for the Windows commands below. In VS Code, choose **Terminal → Select Default Profile → Command Prompt**, then open a new terminal.

## 1. Create and activate the virtual environment

Create the environment once. Activate it again whenever you open a new terminal to run the frontend, backend, or tests.

### macOS / Linux (Bash or Zsh)

```bash
cd /path/to/ollama-based-gen-ai-local
python3 -m venv .venv
source .venv/bin/activate
```

### Windows (Command Prompt)

```bat
cd /d C:\path\to\ollama-based-gen-ai-local
py -m venv .venv
.venv\Scripts\activate.bat
```

Replace the example path with your project folder. If `py` is unavailable on Windows but `python --version` works, use `python -m venv .venv` instead.

After activation, your terminal usually shows `(.venv)`. Verify that Python points inside this project's `.venv` directory:

```bash
python -c "import sys; print(sys.executable)"
```

Install the dependencies in the activated environment:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

To leave the virtual environment later:

```bash
deactivate
```

## 2. Start Ollama and download the model

Open the Ollama desktop application, or start its server in a separate terminal:

```bash
ollama serve
```

Keep that terminal open if you started the server manually. If Ollama is already running, use the existing server; there is no need to start another instance.

In another terminal, download the model and verify it is installed:

```bash
ollama pull qwen3.5:0.8b
ollama list
```

The list should include `qwen3.5:0.8b`. You only need to download it once. Ollama commands do not require the Python virtual environment.

## 3. Start the backend

Open a terminal in the project root and activate the existing environment:

**macOS / Linux:**

```bash
source .venv/bin/activate
```

**Windows Command Prompt:**

```bat
.venv\Scripts\activate.bat
```

Then run:

```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Keep this terminal running. Check [backend health](http://127.0.0.1:8000/health); `status` should be `ready`. Interactive API documentation is available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## 4. Start the frontend

Open a **second project terminal**, navigate to the same repository root, and activate the environment there too:

**macOS / Linux:**

```bash
source .venv/bin/activate
```

**Windows Command Prompt:**

```bat
.venv\Scripts\activate.bat
```

Then run:

```bash
python -m streamlit run frontend/app.py --server.address 127.0.0.1 --server.port 8501
```

Open [http://127.0.0.1:8501](http://127.0.0.1:8501) to chat. Keep Ollama, the backend, and the frontend running while using the application. Press `Ctrl+C` in a service's terminal to stop it.

## Features and conversation history

- Chat history for the current Streamlit session.
- Temperature control in the sidebar.
- **New chat** to clear the conversation.
- Ollama readiness and model availability checks.
- **Retry reply** when generation fails.

Replies appear after generation finishes. Chat history stays in server-side Streamlit session memory and is not saved to disk. The backend is stateless: the frontend sends the conversation with each request. Requests support up to 100 messages; start a new chat when this limit is reached.

## Project structure

```text
backend/
    __init__.py
    main.py              # FastAPI endpoints and Ollama communication
frontend/
    app.py               # Streamlit chat interface
tests/                  # API tests with mocked Ollama responses
requirements.txt         # Application dependencies
requirements-dev.txt     # Application and test dependencies
```

## Configuration

Environment variables are optional. Set them before starting the relevant service, in that service's terminal. The app does not automatically load `.env` files.

| Variable | Service | Default |
| --- | --- | --- |
| `OLLAMA_BASE_URL` | Backend | `http://127.0.0.1:11434` |
| `OLLAMA_MODEL` | Backend | `qwen3.5:0.8b` |
| `BACKEND_URL` | Frontend | `http://127.0.0.1:8000` |

For example, to set the backend's model:

**macOS / Linux:**

```bash
export OLLAMA_MODEL="qwen3.5:0.8b"
```

**Windows Command Prompt:**

```bat
set "OLLAMA_MODEL=qwen3.5:0.8b"
```

Restart the service after changing its configuration. The defaults use local services and require no cloud API key. Both web services bind to localhost; authentication is not included.

## Run tests

From the project root with the virtual environment activated:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The API tests mock Ollama, so they do not need a running Ollama server or downloaded model.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| `python`, `python3`, or `py` is not recognized | Install Python and reopen the terminal. Use `python3` on macOS/Linux or `py` on Windows when creating the environment. |
| Activation file cannot be found | Run the activation command from the project root and create `.venv` first. On Windows, use Command Prompt with `activate.bat`. |
| `No module named streamlit` or `uvicorn` | Activate `.venv` in that terminal, then run `python -m pip install -r requirements.txt`. |
| Backend or Ollama is offline | Start Ollama and the FastAPI backend. Check the backend terminal for errors. |
| Model is missing | Run `ollama pull qwen3.5:0.8b` and confirm it appears in `ollama list`. |
| Address already in use | Check whether the service is already running. Stop the existing instance before starting another, or configure another port and update the corresponding URL. |
| First reply is slow | Ollama may need time to load the model into memory. Wait for generation to finish. |
| Request exceeds the history limit | Click **New chat** to clear the current conversation. |
