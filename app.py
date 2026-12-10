# ==============================================================================
# 0. REQUIRED LIBRARIES & DEPENDENCIES
# ==============================================================================
# Core web framework
import streamlit as st

# LangChain SQL agent, database utilities, and callback visualizer
from langchain_community.agent_toolkits.sql.base import create_sql_agent
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_community.callbacks.streamlit import StreamlitCallbackHandler

# Google Gemini chat model and core prompt templates
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

# Custom helper functions for session state management
from function import init_state, change_on_api_key, reset_state


# ==============================================================================
# 1. SESSION STATE & PAGE CONFIGURATION
# ==============================================================================
# Initialize required session state variables before rendering UI components
init_state()

# Configure browser tab metadata, layout, and sidebar state
st.set_page_config(
    page_title="InsightSQL | Basic SQL Agent",
    page_icon="📊",
    layout="centered",
    initial_sidebar_state="expanded"
)

# Render main application header and introductory description
st.title("📊 InsightSQL: Basic SQL Agent")

st.markdown(
    """
    <div style="text-align: center; color: #666; font-size: 1.1rem; margin-bottom: 30px;">
        <b>Stop writing complex queries. Start asking questions.</b>
    </div>
    
    Welcome to **InsightSQL**. This application empowers you to interact with your database using natural language. 
    Powered by **Generative AI**, it instantly translates your questions into precise **SQL queries** and executes them to provide real-time, data-driven insights.
    
    ---
    """, 
    unsafe_allow_html=True
)


# ==============================================================================
# 2. SIDEBAR CONFIGURATION & DOCUMENTATION
# ==============================================================================
with st.sidebar:
    st.header("⚙️ Page Configuration")

    st.divider()

    # Securely capture the Google Gemini API key and trigger reset on change
    st.text_input(
        "🔑 Google API Key",
        type="password",
        key="google_api_key",
        on_change=change_on_api_key,
        help="Paste your Google Gemini API Key here. This is required to power the AI agent."
    )

    st.divider()

    # Button to clear chat history while preserving the database connection
    st.button(
        "🔄 Reset Conversation",
        on_click=reset_state,
        use_container_width=True,
        help="Clears the current chat history so you can start a fresh topic."
    )

    # Trigger button to establish SQLite connection and build the SQL toolkit
    connect = st.button(
        "🚀 Connect to Database",
        use_container_width=True,
        help="Initializes the connection to the 'dresses.db' file and builds the AI agent."
    )

    st.divider()

    # Step-by-step usage guide expander
    with st.expander("📖 How to Use"):
        st.markdown(
            """
            1. **Enter API Key:** Paste your Google Gemini API Key in the field above.
            2. **Connect:** Click **'Connect to Database'** to initialize the AI Agent.
            3. **Ask:** Type questions about the data (e.g., *"How many items are rated 5 stars?"*).
            4. **Reset:** Use **'Reset Conversation'** to clear the chat interface. 
               *(Note: This agent is **One-Shot** and has **No Memory**; it treats every question as a brand new request).*
            """
        )

    # Frequently Asked Questions expander
    with st.expander("❓ FAQ"):
        st.markdown(
            """
            **Q: What data is this?**
            A: This app uses a sample SQLite database (`dresses.db`) containing fashion sales data.

            **Q: Can I use my own database?**
            A: Yes! You can replace `dresses.db` with your own SQLite file. 
            For instructions, visit: [InsightSQL-Simple on GitHub](https://github.com/viochris/InsightSQL-Simple).
            
            **Q: Is my data safe?**
            A: Yes. The AI processes the *schema* (table structure) to generate SQL. It only retrieves data rows when explicitly asked.
            
            **Q: Why 'Quota Exceeded'?**
            A: The Google Gemini Free Tier has rate limits. If this happens, wait a minute and try again.
            """
        )

    st.markdown("---")
    
    # Styled HTML footer with author attribution and contact links
    st.markdown(
        """
        <div style="text-align: center; font-size: 0.85rem; color: #888;">
            © 2026 <b>Silvio Christian, Joe</b><br>
            Powered by <b>Google Gemini</b> 🚀<br><br>
            <a href="https://www.linkedin.com/in/silvio-christian-joe/" target="_blank" style="text-decoration: none; margin-right: 10px;">🔗 LinkedIn</a>
            <a href="mailto:viochristian12@gmail.com" style="text-decoration: none;">📧 Email</a>
        </div>
        """, 
        unsafe_allow_html=True
    )


# ==============================================================================
# 3. LLM & DATABASE TOOLKIT INITIALIZATION
# ==============================================================================
# Initialize the Google Gemini chat model once when a valid API key is provided
if st.session_state.google_api_key:
    if st.session_state.llm is None:
        st.session_state.llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash", 
            google_api_key=st.session_state.google_api_key,
            temperature=0.3
        )
        st.toast("AI Engine initialized successfully!", icon="🧠")
else:
    st.warning("Please enter your Google API Key to proceed.", icon="⚠️")

# Connect to the SQLite database and initialize the SQLDatabaseToolkit on demand
if connect and st.session_state.llm is not None:
    if st.session_state.toolkit is None:
        try:
            # Establish connection to the local SQLite database
            db = SQLDatabase.from_uri("sqlite:///dresses.db")

            # Build the SQL toolkit for schema inspection and query execution
            st.session_state.toolkit = SQLDatabaseToolkit(db=db, llm=st.session_state.llm)

            st.toast("✅ Database Connected! System Ready.", icon="🎉")
            
        # Exception handling for database connection failures
        except Exception as e:
            error_str = str(e).lower()

            # Handle malformed SQLAlchemy URI strings
            if "argumenterror" in error_str:
                st.error("❌ Invalid Database URI. Please check the connection string format.", icon="📝")
            
            # Handle missing database files or permission errors
            elif "operationalerror" in error_str:
                st.error("❌ Operational Error. Is 'dresses.db' in the correct folder?", icon="📂")
            
            # Handle all other unexpected connection errors
            else:
                error_msg = f"❌ Connection Failed: {str(e)}"
                st.error(error_msg, icon="🚨")
    else:
        st.toast("⚡ System is already active. Ready to query!", icon="🤖")

elif connect and st.session_state.llm is None:
    st.toast("⚠️ API Key Missing! Please check the sidebar.", icon="🔑")

# Display warning if the database toolkit has not been initialized
if st.session_state.toolkit is None:
    st.warning("⚠️ Database not connected. Please click **'Connect to Database'** in the sidebar.", icon="🔌")


# ==============================================================================
# 4. SQL AGENT EXECUTOR INITIALIZATION
# ==============================================================================
# Initialize the SQL agent once both the LLM and database toolkit are ready
if "agent_executor" not in st.session_state \
    and st.session_state.llm is not None \
    and st.session_state.toolkit is not None:

    try:
        # Custom prompt template ending in a human turn and scratchpad for Gemini compatibility
        custom_prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                "You are an agent designed to interact with a SQL database. "
                "Given an input question, create a syntactically correct SQLite query to run, "
                "then look at the results of the query and return the answer. "
                "Always inspect the available tables and their schemas first before writing a query. "
                "Do not make any DML statements (INSERT, UPDATE, DELETE, DROP etc.) to the database."
            ),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])
        
        # Initialize the SQL agent with native tool-calling enabled
        st.session_state.agent_executor = create_sql_agent(
            llm=st.session_state.llm,
            toolkit=st.session_state.toolkit,
            prompt=custom_prompt,
            verbose=True,
            agent_type="tool-calling"
        )
        
    # Exception handling for agent initialization failures
    except Exception as e:
        error_str = str(e).lower()

        # Handle incompatible LLM or toolkit parameters
        if "valueerror" in error_str:
            st.error("❌ Configuration Error: Invalid LLM or Toolkit parameters provided.", icon="⚙️")
        
        # Handle incompatible output parser formats
        elif "outputparser" in error_str:
            st.error("❌ Parsing Error: The model output format is incompatible with this agent.", icon="🧩")
        
        # Handle all other unexpected initialization errors
        else:
            error_msg = f"❌ Failed to initialize AI Agent: {str(e)}"
            st.error(error_msg, icon="💥")


# ==============================================================================
# 5. CHAT HISTORY & INTERACTIVE QUERY EXECUTION
# ==============================================================================
# Render previously exchanged messages from session state
for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

# Capture and process incoming natural language database queries
if prompt_text := st.chat_input("Ask a question about your data..."):
    
    # Guard Clauses: Ensure LLM, toolkit, and agent executor are all active
    if st.session_state.llm is None:
        st.warning("⚠️ AI Engine is not active. Please enter your API Key in the sidebar.", icon="🚫")
        
    elif st.session_state.toolkit is None:
        st.warning("⚠️ Database Toolkit is missing. Please click 'Connect to Database'.", icon="🔌")
        
    elif not st.session_state.agent_executor:
        st.warning("⚠️ Agent is not initialized. Please reload the connection.", icon="🤖")
        
    else:
        # Append and render user message immediately
        st.session_state.messages.append({"role": "human", "content": prompt_text})
        st.chat_message("human").write(prompt_text)

        # Invoke the SQL agent and render assistant response
        with st.chat_message("ai"):
            try:
                # Initialize callback handler to display live SQL reasoning steps
                st_callback = StreamlitCallbackHandler(st.container())

                # Execute the SQL agent with the Streamlit callback hook
                response = st.session_state.agent_executor.invoke(
                    {"input": prompt_text},
                    {"callbacks": [st_callback]}
                )

                # Validate and display the final natural language answer
                if "output" in response and len(response["output"]) > 0:
                    st.markdown(response["output"])

                # Persist assistant response to session history
                st.session_state.messages.append({"role": "ai", "content": response["output"]})

            # Exception handling for runtime SQL execution and API errors
            except Exception as e:
                error_str = str(e).lower()

                # Handle API quota and rate limit errors (HTTP 429)
                if "429" in error_str or "resource" in error_str:
                    st.error("⏳ API Quota Exceeded. Please wait a moment or check your Google Cloud plan.", icon="🛑")

                # Handle invalid API key or HTTP 400 errors
                elif "api_key" in error_str or "400" in error_str:
                    st.error("🔑 Invalid API Key. Please check your Google API Key in the sidebar.", icon="🚫")

                # Handle LLM output parsing errors
                elif "parsing" in error_str:
                    st.error("🧩 Parsing Error. The model response could not be interpreted. Please try again.", icon="😵‍💫")

                # Handle SQL syntax errors or database locking issues
                elif "operationalerror" in error_str:
                    st.error("🛠️ Database Error. The generated SQL query failed to execute.", icon="📉")

                # Handle all other unexpected runtime errors
                else:
                    error_msg = f"❌ An error occurred: {str(e)}"
                    st.error(error_msg, icon="🚨")
