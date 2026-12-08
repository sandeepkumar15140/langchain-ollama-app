import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory

st.title("Chat with memory")

# --- Keep objects alive across Streamlit reruns ---
if "store" not in st.session_state:
    st.session_state.store = {}      # session_id -> chat history
if "messages" not in st.session_state:
    st.session_state.messages = []   # only used to display the chat on screen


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

chain = prompt_template | ChatOllama(model="llama3.2:latest", temperature=0.7) | StrOutputParser()

chat = RunnableWithMessageHistory(
    chain,
    get_history,
    input_messages_key="question",
    history_messages_key="history",
)

cfg = {"configurable": {"session_id": "user1"}}

# --- Show previous messages ---
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.write(m["content"])

# --- New message ---
question = st.chat_input("Ask something...")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        answer = st.write_stream(chat.stream({"question": question}, config=cfg))
    st.session_state.messages.append({"role": "assistant", "content": answer})

# --- Optional: clear memory ---
if st.sidebar.button("Clear chat"):
    st.session_state.store = {}
    st.session_state.messages = []
    st.rerun()
