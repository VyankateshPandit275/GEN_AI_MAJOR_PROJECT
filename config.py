import os
from dotenv import load_dotenv

# Load environment variables from a .env file into the system's environment variables.
# This allows us to keep sensitive data (like API keys) out of our source code.
load_dotenv()

# Fetch the Google API key from the environment variables.
# This key is required to authenticate with the Gemini API.
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Define which language model we want to use.
# "gemini-2.5-flash" is a fast, capable model perfect for web search agents.
MODEL_NAME = "gemini-2.5-flash"

# Temperature controls the randomness of the model's output.
# 0.0 means completely deterministic (always the same answer).
# 0.2 is very low, meaning the model will give focused, factual, and highly predictable answers.
# 1.0 would mean highly creative and random answers.
TEMPERATURE = 0.2

# When we scrape a webpage, it might have tens of thousands of words.
# We limit the text we extract to 3000 characters to avoid overwhelming the LLM's context window
# and to save on token costs.
MAX_SCRAPE_CHARS = 3000   

# The maximum number of search results to retrieve when using the DuckDuckGo search tool.
# Keeping this number small ensures the agent only looks at the most relevant hits.
MAX_SEARCH_RESULTS = 5    

# The maximum number of steps (iterations) the agent is allowed to take before stopping.
# This is a safety measure to prevent the agent from getting stuck in an infinite loop
# of searching and thinking without ever giving a final answer.
AGENT_MAX_ITERATIONS = 8  