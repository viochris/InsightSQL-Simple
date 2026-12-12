# 📊 InsightSQL (Intelligent Database Assistant)

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?logo=langchain&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Gemini%203.5%20Flash-8E75B2?logo=google&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)
![Status](https://img.shields.io/badge/Status-Beta-yellow)
[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://insightsql-simple.streamlit.app/)

## 📌 Overview
**InsightSQL** is a streamlined AI Data Assistant powered by Google's latest **Gemini 3.5 Flash**.

It bridges the gap between non-technical users and complex databases. Instead of writing SQL queries manually, users can simply ask natural language questions (e.g., *"What is the most expensive dress?"*), and the AI Agent will intelligently analyze the schema, generate the SQL, execute it, and explain the results in plain English.

SQL (Structured Query Language) is the language that databases understand. Normally, getting an answer out of a database means knowing the names of the tables and columns and writing a query in exactly the right syntax. InsightSQL puts an **AI agent** between the user and the database. An agent is a language model that can use tools. Here the tools let it look at the database, run queries, and read the results, and the model decides which tool to use at each step until it can write the final answer.

This is the **Basic SQL Agent** version of the project. It is built on LangChain's standard `create_sql_agent` with the text-based `zero-shot-react-description` agent type. "Zero-shot" means that the agent works from its instructions alone, without worked examples, and this version keeps **no memory** between questions, so every question is handled as a brand new request.

> 🔗 **Try it live:** [InsightSQL on Streamlit Cloud](https://insightsql-simple.streamlit.app/). You will need your own Google Gemini API key.

### ✨ At a Glance
* 💬 **Ask in plain language.** Type a question about your data, and the agent writes and runs the SQL for you.
* 👀 **See the work.** Every tool call of the agent appears live as a card under the question, so the process is not a black box.
* 🔁 **Self-correcting.** If a query fails, the agent reads the error message and can rewrite the query.
* 🌐 **Any language.** The model replies in the language of your question, as the English and Indonesian screenshots show.
* 🗄️ **SQLite ready.** The demo connects to a SQLite file named `dresses.db`, and you can point it at your own SQLite database.

---

## ✨ Key Features

### 🧠 Generative SQL Agent
Powered by `LangChain`'s SQL Toolkit, the agent acts as an autonomous DBA (database administrator). It is given four tools: `sql_db_list_tables`, `sql_db_schema`, `sql_db_query`, and `sql_db_query_checker`. A typical question follows this path:
1.  **Schema Awareness:** It first looks at your table names and columns to understand the data structure. The schema tool returns the definition of each table together with a few sample rows (3 by default), which helps the model to see what the values look like.
2.  **Query Generation:** Translates English questions into syntactically correct SQLite queries.
3.  **Self-Correction:** If a query fails, the agent receives the error message and is instructed to rewrite the query and try again, which fixes many syntax mistakes automatically. By default, LangChain lets an agent take up to 15 reasoning steps for one question.

The instructions that LangChain gives to this kind of agent also set some working rules:
* Unless the question asks for a specific number of rows, the query is limited to at most 10 results.
* The agent should select only the columns that are relevant instead of every column of a table.
* The agent must only use the information returned by its tools to write the final answer.
* The agent is told never to run statements that change data (INSERT, UPDATE, DELETE, DROP, and so on).
* If the question does not seem related to the database, the agent should answer "I don't know".

The model is `gemini-3.5-flash` with a temperature of `0.3`. Temperature controls how much randomness the model uses when it writes, and a low value keeps the generated SQL consistent.

### 👁️ Transparent Reasoning (Glass Box AI)
* **Streamlit Callback Handler:** You aren't just getting an answer, you see the "brain" at work. The UI displays the Agent's steps in real-time, with each tool call shown as a card.
* **What a card shows:** The title of a card is the tool name followed by the start of the tool input. For the SQL tool, this is the beginning of the generated query. Titles are cut after 60 characters and end with "...", so a long query is shown only in part. Opening a card shows the result that the tool returned. A "Complete!" card marks the end of each step.
* **Server console:** The agent is created with `verbose=True`, so the full reasoning text, including the complete SQL, is also printed in the terminal where Streamlit runs.
* **Visual Feedback:** Uses interactive toast notifications (`st.toast`), which are small pop-up messages, and status icons to keep you informed about connection states and errors.

### 🌐 Multilingual Answers
The app has no language setting. The model simply replies in the language in which the question was written. The gallery below shows the same analysis question asked in English and in Indonesian, and each is answered in the language of the question.

### 🛡️ Robust Error Handling
Designed to handle real-world API constraints. Errors are caught in three places, and each shows a friendly message instead of a crash:
* **While connecting to the database:** a missing database file, an invalid database address, an operational error such as an unreadable file, or any other connection failure.
* **While creating the agent:** invalid model or toolkit settings, an output parsing problem, or any other failure.
* **While answering a question:** an exceeded API quota (`429 Resource Exhausted`), an invalid API key, a parsing error in the model output, a failed SQL query, or any other error, which is shown together with its technical details.
* **Guard Messages:** If the API key is missing, the database is not connected, or the agent is not ready, the app tells the user what to do instead of failing silently.
* **Security:** The API key is typed into a masked password field and is kept only in the session state of the browser tab.

### ⚡ Session & State Management
* **Singleton Pattern:** Ensures the LLM and Toolkit are only initialized once per session to save resources.
* **Smart Reset:** Allows users to reset conversation history without breaking the database connection.
* **API Key Protection:** Entering a different API key resets the connection, so the model and the database toolkit are created again with the new key.

### 📖 Built-in Help
A collapsible **"📖 How to Use"** panel with four steps and an **"❓ FAQ"** panel with four questions sit in the sidebar, above a footer with the author name and LinkedIn and email links.

---

## 🎯 Context & Problem Statement

InsightSQL is built around a common situation: the answer a person needs is sitting in a database, but getting it out requires skills that many people do not have. Several things make that harder than it needs to be. Each one below describes a real friction point that the app is designed around, and the sections after it explain how the app answers each of them.

### 🗄️ The Problems
1. **Querying a database requires knowing SQL.** A manager, an analyst, or a student who only wants to know "how many items are rated 5 stars" must either learn SQL or ask someone else to run the query.
2. **Even simple questions need a look at the structure first.** To write a correct query, a person has to find out which tables exist and what the columns are called. A wrong name or a small syntax error makes the query fail.
3. **An AI answer alone is hard to trust.** A fluent sentence such as "the casual style is more successful" does not show which data it came from or how the numbers were produced.
4. **Generated queries can fail.** A language model can write SQL with a wrong column name or a syntax mistake, and a tool that simply stops at the first error is frustrating to use.
5. **People ask questions in their own language.** A user who thinks in Indonesian should not need to translate a question into English before asking it.

### 💡 The Solution
Each of them maps onto a part of the application:
1. 💬 **Addressing the SQL barrier.** The user types a question in natural language, and the agent translates it into SQL, runs it, and reports the result as a plain sentence.
2. 🧭 **Addressing the structure lookup.** The agent explores the database by itself. It lists the tables and reads the schema before it writes a query, so the user does not have to know the table or column names.
3. 👀 **Addressing trust.** Every tool call of the agent is shown as a card under the answer, so the user can see which tools were used, the start of the SQL that was run, and the data that came back.
4. 🔁 **Addressing failed queries.** When a query returns an error, the agent reads the error message and can rewrite the query and try again.
5. 🌐 **Addressing the language gap.** The model replies in the language of the question, so English and Indonesian questions both work.

### 🧩 Problem, Solution, and Where It Lives in the Code

| Problem | How InsightSQL addresses it | Where to find it |
| :--- | :--- | :--- |
| SQL knowledge is required | Natural language to SQL with an agent | Agent creation (section 4) and chat execution (section 5) in `app.py` |
| Structure must be known first | Agent lists tables and reads the schema itself | `SQLDatabaseToolkit` built in section 3 of `app.py` |
| AI answers are hard to trust | Live tool cards from `StreamlitCallbackHandler` | Chat execution (section 5) in `app.py` |
| Queries can fail | Error messages go back to the agent, which can rewrite the query | Default instructions of `create_sql_agent` |
| Language gap | The model answers in the language of the question | The model itself, there is no language setting |

### 🧭 Why This App Was Built
The goal of InsightSQL is to let anyone ask questions about the data in a database without learning SQL. The app keeps the experience simple: enter a key, connect, and ask. At the same time, it puts the agent's work on screen so that the user can see how an answer was produced instead of just trusting it.

This version deliberately stays small. It uses the standard LangChain SQL agent with no memory and no extra tooling, which makes it a clear and easy-to-read starting point for text-to-SQL. The limitations below explain what that means in practice, and the upgrade path points to the more advanced version of the project.

---

## 🛠️ Tech Stack
* **LLM:** Google Gemini 3.5 Flash (`gemini-3.5-flash`, `temperature=0.3` for consistent SQL).
* **Framework:** Streamlit.
* **Orchestration:** LangChain Community (SQL Agent, `SQLDatabaseToolkit`).
* **Database:** SQLite via SQLAlchemy.

### 🧩 Component Roles
The table below lists each part of the app, the tool used for it, and what that tool is responsible for.

| Layer | Tool | Role |
| :--- | :--- | :--- |
| **Frontend & state** | Streamlit (`st.session_state`, sidebar, chat UI, expanders, toasts) | Page layout, API key input, buttons, chat display, and the in-session memory for messages, the model, the toolkit, and the agent |
| **LLM** | `ChatGoogleGenerativeAI` with `gemini-3.5-flash` | Writes the reasoning steps, the SQL queries, and the final answer |
| **Database access** | `SQLDatabase` over SQLAlchemy, with SQLite | Opens `dresses.db` in read-only mode, reads its structure, and runs queries |
| **Toolkit** | `SQLDatabaseToolkit` | Provides the four tools: list tables, read schema, run a query, and check a query |
| **Agent** | `create_sql_agent` with `zero-shot-react-description` | Runs the think, act, observe loop and writes the final answer, with no conversation memory |
| **Live reasoning view** | `StreamlitCallbackHandler` | Shows the agent's tool calls as cards in the chat |
| **Helpers** | `function.py` | Session state setup and the callbacks for resetting the chat and for changing the API key |

---

## 🚀 How It Works
1.  **Setup:** The user enters a Google Gemini API Key, and the app creates the AI model.
2.  **Connect:** The user clicks **Connect to Database**. The app opens the SQLite file and builds the SQL toolkit and the agent.
3.  **Ask:** The user types a question in the chat box.
4.  **Explore and Query:** The agent lists the tables, reads the schema, writes a SQL query, and runs it.
5.  **Answer:** The agent turns the result into a plain-language answer, and the tool cards stay visible under it.

### 🔎 The Workflow in Detail
**Preparing the system**
1.  **Model.** As soon as an API key is entered, the app creates the `gemini-3.5-flash` model once and shows a toast that the AI engine is ready. Until a key exists, a warning asks for it.
2.  **Connection.** When the user clicks **Connect to Database**, the app first checks that `dresses.db` exists, then opens it in read-only mode and builds the `SQLDatabaseToolkit` from the database and the model. A toast confirms the connection. If the system is already connected, a toast says so. If the key is missing, a toast asks for it.
3.  **Agent.** Once both the model and the toolkit exist, the app creates the SQL agent with `create_sql_agent`, using the `zero-shot-react-description` type and `verbose=True`.

**Answering a question**
1.  **Guards.** If the model, the toolkit, or the agent is missing, the app shows a warning and stops.
2.  **Exploring.** The agent calls `sql_db_list_tables` to see which tables exist and `sql_db_schema` to read the structure of the relevant table, including a few sample rows.
3.  **Querying.** The agent writes a SQL query and runs it with `sql_db_query`. If the query fails, the error comes back as an observation, and the agent can rewrite the query.
4.  **Answering.** The agent writes the final answer from the query result and the app shows it. The tool cards remain visible above the answer.
5.  **History.** The question and the answer are added to the chat on the screen. The agent itself does not receive this history, so the next question is treated as a new request.

### 🔄 Application Flowchart

```mermaid
flowchart TD
    A["User enters Google API Key (sidebar)"] --> B["Gemini 3.5 Flash model is created"]
    B --> C["Click Connect to Database"]
    C --> D["Check that dresses.db exists, open it read-only, and build the SQL toolkit"]
    D --> E["Create zero-shot ReAct SQL agent with four SQL tools"]
    E --> F["User asks a question in the chat"]
    F --> G["Agent lists the tables with sql_db_list_tables"]
    G --> H["Agent reads the schema with sql_db_schema"]
    H --> I["Agent writes SQL and runs it with sql_db_query"]
    I --> J{"Query succeeded?"}
    J -- "No" --> K["Read the error, rewrite the query, try again"]
    K --> I
    J -- "Yes" --> L["Agent writes the answer in plain language"]
    L --> M["Answer shown with the tool cards, no memory kept by the agent"]
    M --> F
```

### 🧭 Interface Walkthrough
The page uses a centered layout with the sidebar expanded. The browser tab is titled "InsightSQL | Basic SQL Agent", and the page heading reads "📊 InsightSQL: Basic SQL Agent".

**Sidebar (⚙️ Page Configuration)**
* **🔑 Google API Key:** A password field with a help tooltip. Changing the key resets the chat, the model, the toolkit, and the agent.
* **🔄 Reset Conversation:** Clears the chat on the screen and keeps the database connection.
* **🚀 Connect to Database:** Opens the SQLite file and builds the toolkit and the agent.
* **📖 How to Use:** A four-step guide covering the API key, the connection, asking questions, and resetting. It also reminds the user that the agent has no memory and treats every question as a new request.
* **❓ FAQ:** Answers four questions about what the sample data is, whether you can use your own database, whether your data is safe, and why a quota error can appear.
* **Footer:** The author name, a "Powered by Google Gemini" line, and LinkedIn and email links.

**Main area**
* **Heading and introduction:** The title, the tagline "Stop writing complex queries. Start asking questions.", and a short description of the app.
* **Warning banners:** While no API key is entered, a warning asks for it. While the database is not connected, a second warning asks the user to click **Connect to Database**.
* **Chat area:** Earlier questions and answers, the chat box "Ask a question about your data...", and, for a new question, the live tool cards followed by the answer.

### 🔁 Session Behavior Worth Knowing
* The chat, the model, the toolkit, and the agent live in Streamlit session state, which is the temporary memory that Streamlit keeps for one open browser tab. Refreshing the page wipes all of it, and the database must be connected again.
* **Reset Conversation** only clears the messages on the screen. The connection and the agent stay active, so the user can start a new topic right away.
* Changing the **API key** clears the chat and also removes the model, the toolkit, and the agent. Click **Connect to Database** again after entering the new key.
* The agent has **no memory**. Even though earlier messages stay visible on the screen, a follow-up such as "and for the second one?" does not work. Write each question so that it can be understood on its own.

---

## 📦 Installation & Usage

### 📋 Prerequisites
* **Python** 3.10 or newer. The pinned Streamlit version (1.52.2) requires it.
* **Package Manager** pip
* A **Google Gemini API Key** (subject to the quota limits of your Google account or plan)
* A **SQLite database file** (the demo uses `dresses.db`)
* An internet connection, since the app calls the Gemini API

### 🛠️ Setup

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/viochris/InsightSQL-Simple.git
    cd InsightSQL-Simple
    ```

2.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Setup Your Database**
    * Place your SQLite file (e.g., `dresses.db`) in the project folder.
    * **Crucial:** If your file is named differently, open `app.py`, find the database connection section (section 3), and change the filename in both places:

    ```python
    # Change 'dresses.db' to your actual filename in both lines
    if not os.path.exists("your_database_name.db"):
        raise FileNotFoundError("your_database_name.db was not found in the project folder.")
    db = SQLDatabase.from_uri("sqlite:///file:your_database_name.db?mode=ro&uri=true")
    ```

4.  **Run the Application**
    ```bash
    streamlit run app.py
    ```

> ℹ️ **Note:** `requirements.txt` pins every package to an exact version: `streamlit` (1.52.2), `langchain` (0.3.27), `langchain-community` (0.3.30), `langchain-google-genai` (2.1.12), and `sqlalchemy` (2.0.45). Keep these versions, because the app uses LangChain classes that newer major versions may move or remove. The database path is relative, so start the app from the project folder. `app.py` imports its helpers from `function.py`, so keep both files in the same folder.

> 💡 **Tip:** A virtual environment is recommended to avoid dependency conflicts (`python -m venv venv`, then activate it before running `pip install`).

### 🗂️ Project Structure

```text
InsightSQL-Simple/
├── app.py                # Main Streamlit app: UI, model, database connection, SQL agent, chat
├── function.py           # Helpers: session state, reset and API key callbacks
├── requirements.txt      # Python dependencies
├── dresses.db            # Sample SQLite database used by the demo
├── assets/               # Screenshots used in this README
│   ├── home_ui.png
│   ├── used_ui.png
│   ├── complex_question_example_en.png
│   └── complex_question_example_id.png
└── README.md
```

### 🚀 Usage Guide

1.  **Configuration:**
    * Enter your **Google Gemini API Key** in the sidebar.
2.  **Connect:**
    * Click the **"🚀 Connect to Database"** button.
    * Wait for the "✅ Database Connected! System Ready." toast notification.
3.  **Query:**
    * Type your question in the chat bar (e.g., *"Count the total items in the table"*).
    * Watch the tool cards that appear under your question. The `sql_db_query` card shows the start of the SQL that was generated, and opening a card shows the result that the tool returned.
4.  **Reset:**
    * Use **"🔄 Reset Conversation"** to clear the chat history but keep the database connection active.

---

## 💡 Best Practices & FAQ

* **What data is in the demo?**
    The demo uses a sample SQLite database named `dresses.db` that holds fashion data about dresses. The gallery questions use its `Style`, `Rating`, and `Recommendation` information.

* **Can I use my own database?**
    Yes, as long as it is a SQLite file. Put it in the project folder and change the filename in the database connection section of `app.py`, as described in the setup.

* **Is my data safe?**
    The AI works from the structure of your tables. Besides the table definitions, the schema tool also returns a few sample rows (3 by default), and the results of the queries that the agent runs are sent back to the model. All of this text is sent to Google's API, so avoid connecting a database that holds information that must not leave your control. The connection itself is read-only, so the agent can read your data but cannot change it.

* **How should I phrase questions?**
    Make each question complete on its own, because the agent does not remember earlier questions. Name the columns or the values you care about when you can, for example *"What is the average Rating of the Casual style?"*, and say how many rows you want if you need more than 10.

* **Why do I get a "Quota Exceeded" message?**
    The Google Gemini free tier has rate limits, and one question can use several model calls. If it happens, wait a minute and try again.

* **Why is the SQL in the card cut off?**
    A card title shows only the first 60 characters of the tool input. The full query is printed in the terminal where Streamlit runs.

---

## 📷 Gallery

This gallery shows the app in four screenshots, from the landing page to complex analysis questions in two languages. Each image has a short explanation of what it shows, what it is for, and what is happening in it.

### 1. Landing Interface
![Home UI](assets/home_ui.png)
This is the screen right after the app opens, before an API key is entered. The sidebar shows the **Page Configuration** section with an empty **Google API Key** field, the **Reset Conversation** and **Connect to Database** buttons, and the collapsed **How to Use** and **FAQ** panels. The main area shows the title "InsightSQL: Basic SQL Agent", the tagline "Stop writing complex queries. Start asking questions.", and a short description of the app. Two yellow warnings follow. The first asks the user to enter the Google API Key, and the second says that the database is not connected and asks the user to click **Connect to Database**. The chat box already waits at the bottom with the hint "Ask a question about your data...".

### 2. Intelligent SQL Execution
![Active Session](assets/used_ui.png)
This screenshot shows the core experience. The API key is filled in, and the user asked in Indonesian how many dresses of the "cute" style have a rating above 4. Under the question, the tool cards show the agent's steps in order: `sql_db_list_tables` to see which tables exist, `sql_db_schema` for the table `dresses`, and then `sql_db_query`, whose title shows the start of the generated query, `SELECT COUNT(*) FROM dresses WHERE Style = 'cute'...`. The title is cut off because the query is longer than 60 characters. "Complete!" cards mark the end of the steps. The answer below states that there are 32 dresses of the "cute" style with a rating above 4, written in Indonesian like the question.

### 3. Deep Analytical Reasoning
Going beyond simple queries. This section demonstrates the agent's ability to perform comparative analysis and provide qualitative explanations based on the retrieved data, supporting both English and Indonesian contexts.

**🇬🇧 English Context**
![Complex Analysis (English)](assets/complex_question_example_en.png)
The user asked the agent to compare the "Sexy" and "Casual" styles by average Rating and total Recommendations and to explain which one is more successful. The tool cards show the same exploration steps, followed by a `sql_db_query` call whose title shows the start of a query that calculates `AVG(Rating)` and a sum of the recommendations for each style. The answer reports that the "Casual" style has an average rating of 3.58 and 89 recommendations, while the "Sexy" style has 3.38 and 28, and it concludes that "Casual" appears to be more successful because it is higher on both measures.

**🇮🇩 Indonesian Context**
![Complex Analysis (Indonesian)](assets/complex_question_example_id.png)
The same question is asked in Indonesian. The agent follows the same steps and reaches the same numbers, 3.58 and 89 for "Casual" and 3.38 and 28 for "Sexy", and it writes the answer in Indonesian. This time the answer is arranged as a short comparison with two bullet points, followed by a cautious interpretation that uses the word "mungkin" (maybe). The interpretation suggests that the casual style may be liked more widely by customers. This part is the model's own reasoning, and it is not a fact that was read from the database.

---

## ⚠️ System Limitations

### 🏗️ Architectural Limitations
* **Session volatility.** The chat, the model, the toolkit, and the agent live in memory (Streamlit session state). Refreshing the browser clears them, and the database must be connected again.
* **No memory between questions.** This agent is one-shot. Each question is handled as a brand new request, so follow-up questions that depend on the previous answer do not work, even though the earlier messages are still displayed.
* **Agent overhead.** The agent can take several reasoning steps and several model calls for one question. This makes answers slower and uses more API quota than a single direct query would.
* **Zero-shot architecture.** This version utilizes the standard `create_sql_agent`. While powerful for straightforward queries, it operates primarily as a **Zero-Shot** agent. It may struggle with extremely complex `JOIN` operations across multiple tables without context, and with ambiguous column names if the schema is not descriptive.
* **The full SQL is not shown on the screen.** A card title shows only the first 60 characters of the query. The complete text appears in the terminal where Streamlit runs.
* **Default row limit.** Unless the question names a number, the agent is instructed to limit a query to 10 results.
* **Read-only access.** The agent is told never to run statements that change data, and the app also opens the database in read-only mode (`mode=ro`), so SQLite rejects any attempt to write. The agent can still read every table in the file, so connect only a database that you are comfortable sharing with the model.
* **Database format and location.** The app is currently optimized for **SQLite (`.db`)** files only. The database file must reside in the same directory from which the app is started, because the path is relative. If the file is missing, the app shows a "Connection Failed" message that says the file was not found.
* **Fixed settings.** The model name, the temperature, and the database filename are set in the code and cannot be changed from the interface.
* **Bring your own API key.** The app depends on the user's own Gemini key and its quota. Table definitions, sample rows, and query results are sent to Google's API.
* **No streaming of the final answer.** The tool cards appear live, but the final answer is displayed when the agent finishes.

### 🔬 Model & Domain Limitations
* **Answers are not guaranteed to be correct.** A generated query can run successfully and still answer a slightly different question than the one you meant. Check important results against the data, and read the tool cards to see which query was used.
* **Explanations are interpretations.** When the agent explains why a result happened, as in the Indonesian comparison example, that explanation comes from the model's general reasoning and is not stored in the database.
* **Language is not enforced.** The model replies in the language of the question, but there is no setting or rule that guarantees it.
* **Vague questions can be misread.** If a question does not name the right column or value, the agent has to guess which ones are meant.

### 🚀 Upgrade Path: Advanced ReAct Agent
The advanced **ReAct (Reasoning + Acting) Agent** version is available as a separate project.
👉 **Check out the repository here:** [InsightSQL-ReAct-Engine](https://github.com/viochris/InsightSQL-ReAct-Engine.git)
This upgraded architecture is aimed at the points where the basic agent is limited:
* **Better multi-step reasoning:** Capable of breaking down complex questions into logical steps.
* **Memory persistence across complex analysis:** Keeps context during longer conversations.
* **Higher accuracy on vague user queries:** Uses logic to infer intent better than a standard zero-shot agent.

---

## 🚀 Future Work
* **Show the full SQL query.** Display the complete generated query in the interface, not only the first 60 characters in the card title.
* **Database selection.** Let users upload a SQLite file or type its name in the interface instead of editing the code.
* **Conversation memory.** Add memory so that follow-up questions can refer to earlier answers.
* **Language and model settings.** Let users choose the response language, the model, and the temperature from the sidebar.
* **Chat export.** Let users download the conversation and the generated queries.
* **Streaming answers.** Show the final answer as it is written, which makes long answers feel faster.

---
**Author:** [Silvio Christian, Joe](https://www.linkedin.com/in/silvio-christian-joe)
*"Stop writing complex queries. Start asking questions."*
