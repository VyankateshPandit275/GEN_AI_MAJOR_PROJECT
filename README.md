# 🔍 AI Web Search Agent

An intelligent, autonomous Web Search Agent built using modern Generative AI frameworks. This agent can receive a user query, determine if it needs to search the internet, read and scrape website contents, perform calculations, and return a beautifully formatted summary.

## 🚀 Project Overview

This project demonstrates how to build a **ReAct (Reasoning and Acting)** agent using Google's Gemini models and LangChain's latest graph-based orchestration framework, **LangGraph**. 

Instead of a basic chatbot that simply answers from its pre-trained memory, this agent acts autonomously. It thinks about your prompt, searches the live internet, reads the text from the search results, calculates numbers if necessary, and only then formulates a final answer.

## 🛠️ Tech Stack & Architecture: What We Used and Why

Here is a complete breakdown of the technologies used in this project and the specific reason why they were chosen:

### 1. **Google Gemini 2.5 Flash** (`langchain-google-genai`)
- **What it is:** The core Large Language Model (LLM) powering the agent's "brain".
- **Why we used it:** Gemini 2.5 Flash is incredibly fast, cost-effective, and has a massive context window. It excels at "tool calling"—the ability to look at a list of available tools (like a search engine or a calculator) and decide which one to use based on the user's question.

### 2. **LangGraph & LangChain Core** (`langgraph`, `langchain-core`)
- **What it is:** The orchestration framework that directs the agent.
- **Why we used it:** While older projects used LangChain's `AgentExecutor`, we used LangGraph's `create_react_agent` because it is the modern standard. It treats the agent's thought process as a state machine (a graph), making it far more reliable, easier to debug, and capable of handling complex multi-step reasoning loops.

### 3. **Streamlit** (`streamlit`)
- **What it is:** A rapid web-app development framework for Python.
- **Why we used it:** It allows us to build a beautiful, interactive chat UI in just a few lines of code. Streamlit's `st.session_state` is perfect for keeping track of the chat history, and `st.expander` lets us neatly hide/show the agent's internal thought process.

### 4. **DuckDuckGo Search** (`duckduckgo-search`)
- **What it is:** A Python library to perform web searches without needing an expensive Google Search API key.
- **Why we used it:** It acts as the agent's eyes. When a user asks about current events, the agent uses this tool to find the most relevant top 5 URLs on the internet instantly.

### 5. **BeautifulSoup** (`beautifulsoup4`)
- **What it is:** A library for pulling data out of HTML and XML files.
- **Why we used it:** Search engine snippets are often too short. If the agent needs to read a full article, it uses our custom Web Scraper tool. BeautifulSoup parses the webpage's raw code, strips away the junk (ads, navigation bars, scripts), and feeds clean text back into the LLM.

### 6. **Python `dotenv`** (`python-dotenv`)
- **What it is:** A tool to read key-value pairs from a `.env` file into environment variables.
- **Why we used it:** Security. It ensures that the highly sensitive `GOOGLE_API_KEY` is never hardcoded directly into the Python scripts where it could be accidentally uploaded to GitHub.

---

## 📁 Project Structure

- **`app.py`**: The main frontend built with Streamlit. Handles the UI, chat history, and displaying the reasoning steps.
- **`agent.py`**: The "brain" of the project. It initializes the Gemini LLM, loads the tools, and compiles the LangGraph ReAct agent.
- **`tools.py`**: Contains the tools the agent is allowed to use (`search_tool`, `scraper_tool`, `calculator_tool`), defined using the modern `@tool` decorator.
- **`utils.py`**: Helper functions that do the heavy lifting, including the web scraping logic and functions to extract the AI's internal thought process from LangGraph's complex message dictionaries.
- **`config.py`**: Stores global variables, limits, and loads the environment API keys.

---

## 💻 How to Run Locally

### 1. Setup the Environment
Ensure you have Python 3.10 or 3.11 installed. Create and activate a virtual environment:

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
.\venv\Scripts\Activate.ps1

# Activate (Mac/Linux)
source venv/bin/activate
```

### 2. Install Dependencies
Install all required libraries using the `requirements.txt` file:
```bash
pip install -r requirements.txt
```

### 3. Add Your API Key
Create a `.env` file in the root directory of the project and add your Google Gemini API key:
```env
GOOGLE_API_KEY=your_actual_api_key_here
```

### 4. Start the Application
Run the Streamlit application:
```bash
streamlit run app.py
```
This will automatically open the Web Search Agent in your default web browser!

---

## 🧪 Example Queries to Try

Once the app is running, try asking the agent:
1. *"What are the latest AI trends in 2026?"* (Tests Web Search)
2. *"What is 15% of 2847?"* (Tests Calculator)
3. *"Search for the Wikipedia page on Quantum Computing and summarize the main concepts."* (Tests Search + Web Scraper workflow)
