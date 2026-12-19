import ollama
import streamlit as st
import time
from agent import ChatAgent
from memory import Memory, MemoryManager

st.set_page_config(page_title="Ollama Dual-Agent RAG Chat", layout="wide")

st.title("🤖 Ollama Dual-Agent Conversation with RAG Memory")

# Sidebar Configuration
st.sidebar.header("Agent Configuration")

import subprocess

def get_ollama_models():
    try:
        # Run 'ollama list' command
        result = subprocess.run(['ollama', 'list'], capture_output=True, text=True)
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            models = []
            # Skip header line (NAME ID SIZE MODIFIED)
            for line in lines[1:]:
                if line.strip():
                    parts = line.split()
                    if parts:
                        models.append(parts[0])
            return models
        else:
            st.sidebar.error(f"Error fetching models: {result.stderr}")
            return ["llama3", "mistral"]
    except Exception as e:
        st.sidebar.error(f"Could not fetch models: {e}")
        return ["llama3", "mistral"]

if "available_models" not in st.session_state:
    st.session_state.available_models = get_ollama_models()

available_models = st.session_state.available_models

if st.sidebar.button("Refresh Models"):
    st.session_state.available_models = get_ollama_models()
    st.rerun()

# Agent A Config
st.sidebar.subheader("Agent A")
agent_a_name = st.sidebar.text_input("Name", "Agent Alice", key="a_name")
agent_a_model = st.sidebar.selectbox("Model", available_models, index=0 if available_models else 0, key="a_model")
agent_a_prompt = st.sidebar.text_area("System Prompt", "You are Alice, a curious scientist who loves to ask questions about the universe.", key="a_prompt")

# Agent B Config
st.sidebar.subheader("Agent B")
agent_b_name = st.sidebar.text_input("Name", "Agent Bob", key="b_name")
# Try to select a different model for B if available, else first
default_b_index = 1 if len(available_models) > 1 else 0
agent_b_model = st.sidebar.selectbox("Model", available_models, index=default_b_index, key="b_model")
agent_b_prompt = st.sidebar.text_area("System Prompt", "You are Bob, a philosophical poet who answers with metaphors.", key="b_prompt")

# --- Memory Management ---
st.sidebar.header("Memory Management")

# List databases
available_dbs = MemoryManager.list_databases()
if not available_dbs:
    MemoryManager.create_database("default")
    available_dbs = ["default"]

# Session state for active DB
if "active_db" not in st.session_state:
    st.session_state.active_db = "default" if "default" in available_dbs else available_dbs[0]

# DB Selector
selected_db = st.sidebar.selectbox(
    "Select Active Database", 
    available_dbs, 
    index=available_dbs.index(st.session_state.active_db) if st.session_state.active_db in available_dbs else 0
)

# Handle DB Switch
if selected_db != st.session_state.active_db:
    st.session_state.active_db = selected_db
    st.session_state.memory = Memory(db_name=selected_db)
    # Optional: Clear chat history when switching memory context? 
    # Usually yes, as the conversation context changes.
    st.session_state.history = [] 
    st.rerun()

# Manage UI
with st.sidebar.expander("Manage Databases"):
    st.markdown("### Create New")
    new_db_name = st.text_input("New Database Name", key="new_db_input")
    if st.button("Create Database"):
        if new_db_name:
            success, msg = MemoryManager.create_database(new_db_name)
            if success:
                st.success(msg)
                time.sleep(0.5)
                st.rerun()
            else:
                st.error(msg)
    
    st.markdown("### Actions on Active DB")
    st.info(f"Active: **{st.session_state.active_db}**")
    
    # Copy
    copy_dest = st.text_input("Copy to (Name)", key="copy_db_input")
    if st.button("Copy Active DB"):
        if copy_dest:
            success, msg = MemoryManager.copy_database(st.session_state.active_db, copy_dest)
            if success:
                st.success(msg)
                time.sleep(0.5)
                st.rerun()
            else:
                st.error(msg)
                
    # Delete
    if st.button("Delete Active DB", type="primary"):
        if len(available_dbs) <= 1:
            st.error("Cannot delete the last database.")
        else:
            success, msg = MemoryManager.delete_database(st.session_state.active_db)
            if success:
                st.success(msg)
                # Switch to another one
                remaining = MemoryManager.list_databases()
                st.session_state.active_db = remaining[0]
                st.session_state.memory = Memory(db_name=st.session_state.active_db)
                st.session_state.history = []
                time.sleep(0.5)
                st.rerun()
            else:
                st.error(msg)

# Shared Memory Initialization (ensure it exists if not already set by switch)
if "memory" not in st.session_state:
    st.session_state.memory = Memory(db_name=st.session_state.active_db)

# Creativity Controls
st.sidebar.subheader("Creativity Settings")
temperature = st.sidebar.slider("Creativity (Temperature)", 0.0, 1.0, 0.7, 0.1)
repetition_threshold = st.sidebar.slider("Repetition Threshold (Higher = Less Sensitive)", 0.5, 1.0, 0.9, 0.05, help="How similar previous messages must be to trigger a subject change. 1.0 means exact duplicates only.")
memory_count = st.sidebar.slider("Memory Retrieval Count (N)", 2, 30, 4, 1, help="Top N relevant memories + N/2 random memories will be retrieved.")
history_limit = st.sidebar.slider("Chat History Display Limit", 5, 50, 10, 1, help="Number of most recent messages to show in the chat window.")

# Initialize Agents
# We pass the temperature as an option to Ollama options
agent_a = ChatAgent(agent_a_name, agent_a_model, agent_a_prompt, st.session_state.memory, temperature=temperature)
agent_b = ChatAgent(agent_b_name, agent_b_model, agent_b_prompt, st.session_state.memory, temperature=temperature)


# Conversation History in Session State
if "history" not in st.session_state:
    st.session_state.history = []

# Control Variables
if "running" not in st.session_state:
    st.session_state.running = False

def start_chat():
    st.session_state.running = True

def stop_chat():
    st.session_state.running = False

col1, col2 = st.columns(2)
with col1:
    st.button("Start Conversation", on_click=start_chat)
with col2:
    st.button("Stop/Pause", on_click=stop_chat)

# If history is empty, seed it with a starter message from Agent A (or let user start)
# For simplicity, let's have a manual trigger or auto-start with A.
if st.session_state.running and not st.session_state.history:
    # Seed
    initial_msg = "Hello! Who are you?"
    st.session_state.history.append({"sender": agent_a_name, "message": initial_msg})

# Display Chat History
# Use a scrollable container with fixed height to create a "window" effect
# We iterate in reverse to show newest messages at the top.
# We slice by [-history_limit:] to show only the last N messages.
visible_history = st.session_state.history[-history_limit:]
with st.container(height=500):
    for turn in reversed(visible_history):
        # Custom avatar logic or just use the name implies standard avatar
        # To be very specific, we can use an avatar image if we had one, but name is fine.
        # We also bold the name in the message body for clarity.
        with st.chat_message(turn["sender"]):
            st.write(f"**{turn['sender']}**: {turn['message']}")

# Interaction Loop
# User Intervention
user_input = st.chat_input("Inject a comment...")
if user_input:
    st.session_state.history.append({"sender": "User", "message": user_input})
    st.rerun()

# Interaction Loop
if st.session_state.running:
    last_turn = st.session_state.history[-1]
    last_sender = last_turn["sender"]
    last_message = last_turn["message"]
    
    # Determine who speaks next
    if last_sender == "User":
        # If User spoke, we need to decide who answers.
        # Let's see who spoke BEFORE the user.
        if len(st.session_state.history) >= 2:
            prev_sender = st.session_state.history[-2]["sender"]
            if prev_sender == agent_a_name:
                next_agent = agent_b
                other_name = agent_a_name
            else:
                next_agent = agent_a
                other_name = agent_b_name
        else:
            # User started it or history too short, default to A
            next_agent = agent_a
            other_name = agent_b_name 
            
    elif last_sender == agent_a_name:
        next_agent = agent_b
        other_name = agent_a_name
    else:
        next_agent = agent_a
        other_name = agent_b_name
        
    with st.empty():
        # Pause for pacing before the next agent starts processing
        time.sleep(1)

    with st.spinner(f"{next_agent.name} is thinking..."):
        # Add a small delay for visual pacing
        time.sleep(1) 
        
        # Determine the "other_agent_message" - essentially the last message
        response = next_agent.respond(last_message, st.session_state.history, repetition_threshold=repetition_threshold, n_memories=memory_count)
        
        # Append to history
        st.session_state.history.append({"sender": next_agent.name, "message": response})
        
        # Rerun to update UI
        st.rerun()
