from langgraph.prebuilt import create_react_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from tools import all_tools
from config import GOOGLE_API_KEY, MODEL_NAME, TEMPERATURE

llm = ChatGoogleGenerativeAI(
    model=MODEL_NAME,
    google_api_key=GOOGLE_API_KEY,
    temperature=TEMPERATURE,
)

agent = create_react_agent(llm, all_tools)

res = agent.invoke({"messages": [("user", "What is 15% of 2847?")]})
print(res)
