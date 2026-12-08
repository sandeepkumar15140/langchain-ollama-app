# Local Chatbot with Memory (Streamlit + LangChain + Ollama)

A simple chatbot that runs **fully on your own machine**. It uses a local LLM served by [Ollama](https://ollama.com), orchestrated with [LangChain](https://www.langchain.com/), and presented in a [Streamlit](https://streamlit.io/) chat interface. It remembers earlier messages in the conversation, and no data leaves your computer.

## Features

- Runs offline with a local model (no API keys or cloud costs)
- Chat interface with streaming responses
- Conversation memory within a session
- Clear chat button in the sidebar
- Small footprint, suitable for laptops with limited disk space

## Tech Stack

| Component | Purpose |
|-----------|---------|
| Ollama | Runs the LLM locally |
| LangChain | Builds the prompt, model, and parser chain, and manages message history |
| Streamlit | Web UI |
| Python 3.10+ | Runtime |

## Prerequisites

1. **Python 3.10 or newer**
2. **Ollama** installed from [ollama.com/download](https://ollama.com/download)
3. A pulled model, for example:
   ```bash
   ollama pull llama3.2:latest
   ```
   For a smaller download (about 1.3 GB), use `llama3.2:1b` and update the model name in the code.

## Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR-USERNAME/YOUR-REPO.git
cd YOUR-REPO

# 2. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

# 3. Install dependencies
pip install -r requirements.txt
```

Example `requirements.txt`:

```
streamlit
langchain-core
langchain-ollama
```

## Running the App

Make sure Ollama is running (the desktop app starts it automatically, or run `ollama serve`), then:

```bash
streamlit run langchai_first.py
```

The app opens in your browser, usually at `http://localhost:8501`.

## Usage

1. Type a message in the chat box at the bottom and press Enter.
2. The reply streams in as the model generates it.
3. Ask follow-up questions. The bot remembers what you said earlier in the session.
4. Click **Clear chat** in the sidebar to reset the conversation.

**Quick memory test:**

1. `My name is Sam.`
2. `What is my name?` The bot should answer "Sam".

## How It Works

```
User message
     |
     v
ChatPromptTemplate  (system message + history + new question)
     |
     v
ChatOllama          (local LLM)
     |
     v
StrOutputParser     (plain text)
     |
     v
Streamed to the Streamlit chat window
```

- **Prompt template:** combines a system instruction, the stored history (`MessagesPlaceholder`), and the latest question.
- **`RunnableWithMessageHistory`:** wraps the chain and automatically loads and saves messages for each `session_id`.
- **`InMemoryChatMessageHistory`:** stores the conversation in memory.
- **`st.session_state`:** keeps the history alive across Streamlit reruns. Streamlit re-executes the script on every interaction, so without this the memory would reset on each message.

## Project Structure

```
.
├── langchai_first.py    # Main Streamlit app
├── requirements.txt     # Python dependencies
├── .gitignore           # Excludes .venv, __pycache__, .env
└── README.md
```

## Configuration

| Setting | Where | Default |
|---------|-------|---------|
| Model name | `ChatOllama(model=...)` in the code | `llama3.2:latest` |
| Temperature | `ChatOllama(temperature=...)` | `0.7` |
| System prompt | `ChatPromptTemplate.from_messages(...)` | "You are a helpful assistant." |
| Session ID | `cfg = {"configurable": {"session_id": ...}}` | `user1` |

If Ollama runs on a different address, pass `base_url="http://HOST:11434"` to `ChatOllama`.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Connection refused | Start Ollama (open the app or run `ollama serve`). |
| Model not found | Run `ollama list` and match the model name exactly, including the tag. |
| `KeyError` / `AttributeError` on `st.session_state` | Initialize keys before using them, and make sure you are running the latest saved file. |
| Bot forgets earlier messages | Check that history is stored in `st.session_state`, not in a plain variable that resets on rerun. |
| `ModuleNotFoundError: langchain.memory` | Old API. Use `RunnableWithMessageHistory` from `langchain_core`, as in this project. |
| Slow responses | Use a smaller model such as `llama3.2:1b`. |

## Limitations

- Memory lasts only for the current browser session. Refreshing the page or restarting the app clears it.
- Very long conversations can exceed the model's context window.
- Small models may sometimes miss details from earlier in the chat.

## Roadmap

- [ ] Save chat history to disk (SQLite or JSON)
- [ ] Model selector in the sidebar
- [ ] Chat with your own documents (RAG)
- [ ] Trim or summarize long histories
- [ ] Migrate to LangGraph for more complex workflows

## License

Add your preferred license here (for example, MIT).
