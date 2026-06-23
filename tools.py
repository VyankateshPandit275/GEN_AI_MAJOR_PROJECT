from langchain_core.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun
from utils import scrape_url

# Initialize the DuckDuckGo search tool from the community library.
# This gives us access to a pre-built web searching mechanism.
_ddg = DuckDuckGoSearchRun()

# The @tool decorator tells LangChain that the function below is a tool the agent can use.
# The docstring (the text in triple quotes) is EXTREMELY important. The agent reads this 
# text to understand exactly when and how it should use this specific tool.
@tool
def search_tool(query: str) -> str:
    """
    Search the internet for current information.
    Use this for any question about recent events, news, facts, or trends.
    Input should be a simple search query string.
    """
    # Simply pass the query to DuckDuckGo and return the summarized results
    return _ddg.invoke(query)

@tool
def scraper_tool(url: str) -> str:
    """
    Fetch and read the full text content of a webpage.
    Use this after WebSearch to get detailed content from a specific URL.
    Input: a single full URL (e.g. https://example.com/article).
    """
    url = url.strip()
    
    # Basic validation: ensure the agent actually gave us a URL
    if not url.startswith("http"):
        return "Invalid URL. Provide a full URL starting with http:// or https://"
    
    # Call the helper function we defined in utils.py to do the actual scraping
    return scrape_url(url)

@tool
def calculator_tool(expression: str) -> str:
    """
    Perform arithmetic calculations.
    Input: a math expression like '(100 * 3.5) / 2'.
    Supports +, -, *, /, %, and parentheses only.
    """
    try:
        # Security measure: We only allow basic math characters.
        # This prevents the agent from accidentally or maliciously running python code 
        # like "import os; os.system('rm -rf /')"
        allowed = set("0123456789+-*/().,% ")
        
        # Check if every character in the expression is in our allowed list
        if not all(c in allowed for c in expression):
            return "Only basic arithmetic is supported (+, -, *, /, %, parentheses)."
        
        # Evaluate the math expression. 
        # {"__builtins__": {}} is an extra security layer that disables all built-in Python functions during eval.
        result = eval(expression, {"__builtins__": {}})
        return str(result)
        
    except Exception as e:
        # If the math is invalid (like dividing by zero), tell the agent what went wrong
        return f"Calculation error: {e}"

# Export all our tools in a list so the agent can easily load them
all_tools = [search_tool, scraper_tool, calculator_tool]