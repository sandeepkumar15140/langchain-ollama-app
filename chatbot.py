import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

st.title("Chat with memory (Ollama)")


def get_secret(name: str, default=None):
    """Read a Streamlit secret without crashing if no secrets file exists (local runs)."""
    try:
        return st.secrets.get(name, default)
    except Exception:
        return default


OLLAMA_API_KEY = get_secret("OLLAMA_API_KEY")
CLOUD_MODEL = get_secret("OLLAMA_CLOUD_MODEL", "gemma4:31b")  # use a name from the cloud model list
LOCAL_MODEL = "llama3.2:latest"


@st.cache_resource
def get_llm():
    if OLLAMA_API_KEY:
        # Deployed: call Ollama's cloud API directly (no local Ollama needed)
        return ChatOllama(
            model=CLOUD_MODEL,
            base_url="https://ollama.com",
            client_kwargs={"headers": {"Authorization": f"Bearer {OLLAMA_API_KEY}"}},
            temperature=0.7,
        )
    # Local: talk to Ollama running on your own machine
    return ChatOllama(model=LOCAL_MODEL, temperature=0.7)


st.sidebar.caption("Mode: " + ("Ollama cloud" if OLLAMA_API_KEY else "Local Ollama"))

# --- Keep state across Streamlit reruns ---
if "store" not in st.session_state:
    st.session_state.store = {}
if "messages" not in st.session_state:
    st.session_state.messages = []


def get_history(session_id: str):
    store = st.session_state.store
    if session_id not in store:
        store[session_id] = InMemoryChatMessageHistory()
    return store[session_id]


prompt_template = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant."),
    MessagesPlaceholder("history"),
    ("human", "{question}"),
])

chain = prompt_template | get_llm() | StrOutputParser()

chat = RunnableWithMessageHistory(
    chain,
    get_history,
    input_messages_key="question",
    history_messages_key="history",
)

cfg = {"configurable": {"session_id": "user1"}}

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.write(m["content"])

question = st.chat_input("Ask something...")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        try:
            answer = st.write_stream(chat.stream({"question": question}, config=cfg))
            st.session_state.messages.append({"role": "assistant", "content": answer})
        except Exception as e:
            st.error(f"Model error: {e}")

if st.sidebar.button("Clear chat"):
    st.session_state.store = {}
    st.session_state.messages = []
    st.rerun()
