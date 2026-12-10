# ==============================================================================
# 0. REQUIRED LIBRARIES & DEPENDENCIES
# ==============================================================================
# Core web framework for session state management and UI notifications
import streamlit as st


# ==============================================================================
# 1. SESSION STATE INITIALIZATION
# ==============================================================================
# Initialize required Streamlit session state keys to prevent KeyError exceptions
def init_state():
    """
    Initializes the Session State variables if they do not exist.
    This ensures the app has a stable memory structure across re-runs.
    """
    # Initialize chat history list
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Initialize LLM object placeholder
    if "llm" not in st.session_state:
        st.session_state.llm = None
    
    # Initialize SQL database toolkit placeholder
    if "toolkit" not in st.session_state:
        st.session_state.toolkit = None


# ==============================================================================
# 2. STATE RESET & CALLBACK HANDLERS
# ==============================================================================
# Perform a hard reset on all session components when the API key is modified
def change_on_api_key():
    """
    Triggered when the user modifies the API Key.
    Performs a 'Hard Reset' to ensure the new key is used for future connections.
    """
    # Clear chat history to prevent context mismatch
    st.session_state.messages = []
    
    # Reset LLM and database toolkit to force re-initialization
    st.session_state.llm = None
    st.session_state.toolkit = None
    
    # Remove active agent executor from memory so it rebuilds with the new key
    st.session_state.pop("agent_executor", None)
    
    st.toast("API Key updated! System reset.", icon="🔄")


# Perform a soft reset by clearing only chat history while keeping the DB connection active
def reset_state():
    """
    Triggered when the user clicks 'Reset Conversation'.
    Performs a 'Soft Reset' (clearing only the chat) while keeping the DB connection alive.
    """
    # Clear chat message history
    st.session_state.messages = []
    
    st.toast("Conversation history cleared!", icon="🧹")
