import re
import requests
from bs4 import BeautifulSoup
from config import MAX_SCRAPE_CHARS
from langchain_core.messages import AIMessage, ToolMessage


def scrape_url(url: str) -> str:
    """
    Fetch a URL and return its text content, stripped of HTML tags and formatting.
    This helps the agent 'read' a webpage without getting confused by code.
    """
    try:
        # A User-Agent tells the website what browser/tool is making the request.
        # Some websites block requests that don't look like a real browser.
        headers = {"User-Agent": "Mozilla/5.0 (compatible; WebSearchAgent/1.0)"}
        
        # Make a GET request to download the webpage. Timeout after 8 seconds if it's too slow.
        resp = requests.get(url, headers=headers, timeout=8)
        
        # If the website returned an error (like a 404 Not Found), this will raise an exception.
        resp.raise_for_status()
        
        # Parse the HTML code using BeautifulSoup
        soup = BeautifulSoup(resp.text, "html.parser")

        # We only want the main text. Things like scripts, styles, navigation bars, 
        # and footers are 'noise', so we find and delete them from the parsed HTML.
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        # Extract all the remaining text, separating elements with a space
        text = soup.get_text(separator=" ", strip=True)
        
        # Collapse multiple spaces or newlines into a single space to save space
        text = re.sub(r"\s{2,}", " ", text)
        
        # Cut off the text if it exceeds our maximum limit defined in config.py
        return text[:MAX_SCRAPE_CHARS] + ("..." if len(text) > MAX_SCRAPE_CHARS else "")
    except Exception as e:
        # If anything goes wrong (e.g. invalid URL, site down), return the error gracefully
        # so the agent knows it failed.
        return f"Could not scrape {url}: {e}"


def extract_urls(search_result: str) -> list[str]:
    """
    Uses Regular Expressions (regex) to find and extract all web URLs from a string.
    """
    # Look for http:// or https:// followed by any non-whitespace characters
    return re.findall(r"https?://[^\s\]>\"']+", search_result)


def format_agent_response(response: dict) -> str:
    """
    Extracts the final human-readable text from the complex dictionary object 
    that the LangGraph agent returns.
    """
    # The agent returns a dictionary with a "messages" key, which is a list of all messages.
    messages = response.get("messages", [])
    if messages:
        # The very last message in the list is the agent's final answer to the user.
        last_message = messages[-1]
        content = last_message.content
        
        # In newer LangChain versions, Gemini might return the content as a list of data blocks
        # instead of a plain string (because it can return text + function calls + metadata).
        if isinstance(content, list):
            # Loop through the blocks to find the one that contains the actual text answer
            for block in content:
                if isinstance(block, dict) and block.get("type") == "text":
                    return block.get("text", "")
            return str(content)
        
        # If it's just a normal string, return it directly
        return str(content)
    
    # Fallback in case the response format was completely unexpected
    return str(response)


def get_intermediate_steps(response: dict) -> list:
    """
    Extracts the "thought process" of the agent. It looks at the message history and 
    pairs up every "Tool Call" (what the agent decided to do) with its "Tool Result" 
    (what happened when it did it).
    """
    steps = []
    messages = response.get("messages", [])
    
    # Create a simple class to hold the tool's name and the input it was given
    class Action:
        def __init__(self, tool, tool_input):
            self.tool = tool
            self.tool_input = tool_input

    # Loop through all the messages the agent sent back and forth
    for i, msg in enumerate(messages):
        # If the message is from the AI and contains a request to use a tool
        if isinstance(msg, AIMessage) and msg.tool_calls:
            for tool_call in msg.tool_calls:
                
                # We need to look ahead in the message history to find the result of this tool call.
                # Tool results are stored in 'ToolMessage' objects with matching IDs.
                for tool_msg in messages[i+1:]:
                    if isinstance(tool_msg, ToolMessage) and tool_msg.tool_call_id == tool_call["id"]:
                        # We found the match! Save the action and the observation (result)
                        action = Action(tool_call["name"], str(tool_call["args"]))
                        steps.append((action, tool_msg.content))
                        break
                        
    return steps