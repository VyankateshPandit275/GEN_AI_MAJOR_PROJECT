# We import LangGraph's prebuilt function to create a ReAct (Reasoning and Acting) agent.
# This agent will think about a problem, choose a tool, observe the result, and repeat until it has an answer.
from langgraph.prebuilt import create_react_agent

# Import the Google Gemini language model integration from LangChain
from langchain_google_genai import ChatGoogleGenerativeAI

# Import the tools we created in tools.py
from tools import all_tools

# Import our settings from config.py
from config import GOOGLE_API_KEY, MODEL_NAME, TEMPERATURE


def build_llm():
    """
    Creates and configures the connection to the Large Language Model (Gemini).
    """
    return ChatGoogleGenerativeAI(
        model=MODEL_NAME,                # Which model to use (e.g. gemini-2.5-flash)
        api_key=GOOGLE_API_KEY,          # Our secret password to access Google's API
        temperature=TEMPERATURE,         # How creative (high) or factual (low) the model should be
    )


def build_agent(verbose=True):
    """
    Assembles the AI agent by combining the brain (LLM) and its hands (tools).
    """
    # 1. Get the brain
    llm = build_llm()
    
    # 2. Combine the brain and the tools into a LangGraph agent.
    # The agent is actually a 'compiled graph' under the hood, meaning it has a structured workflow
    # of how it moves between thinking and acting.
    agent = create_react_agent(llm, tools=all_tools)
    
    return agent


def run_agent(query: str, verbose=False):
    """
    The main function to send a question to our agent and get a response.
    """
    # Build the agent
    agent = build_agent(verbose=verbose)
    
    # Feed the user's question into the agent. 
    # LangGraph expects input in a conversational format, so we provide a list of "messages",
    # starting with one from the "user".
    # The agent will return a dictionary containing the entire conversation history, including its answer.
    return agent.invoke({"messages": [("user", query)]})