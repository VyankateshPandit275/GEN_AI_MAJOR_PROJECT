"""
Web Search Agent — main entry point
Run with:  streamlit run app.py
"""

# Streamlit is our frontend library. It makes it incredibly easy to build web apps with python.
import streamlit as st

# Import the logic we wrote in other files
from agent import run_agent
from utils import format_agent_response, get_intermediate_steps

# ── Page config ───────────────────────────────────────────────────────────────
# This sets up the browser tab title and the layout of the web page.
st.set_page_config(
    page_title="Web Search Agent",
    page_icon="🔍",
    layout="centered",
)

# Display the main title at the top of the app
st.title("🔍 Web Search Agent")
st.caption("Powered by Gemini 2.5 Flash · LangChain · DuckDuckGo")

# ── Session state: chat history ───────────────────────────────────────────────
# Streamlit re-runs the ENTIRE script from top to bottom every time you click a button.
# To remember things between clicks (like previous chat messages), we use st.session_state.
if "messages" not in st.session_state:
    st.session_state.messages = []

if "show_steps" not in st.session_state:
    st.session_state.show_steps = False

# ── Sidebar ───────────────────────────────────────────────────────────────────
# st.sidebar puts elements into a panel on the left side of the screen.
with st.sidebar:
    st.header("Settings")
    
    # A toggle switch that lets the user decide if they want to see the AI's internal thoughts.
    show_reasoning = st.toggle("Show agent reasoning steps", value=False)
    st.session_state.show_steps = show_reasoning

    st.divider()
    
    # Just displaying some text to tell the user what tools the agent has.
    st.markdown("**Available tools**")
    st.markdown("- WebSearch — DuckDuckGo")
    st.markdown("- WebScraper — BeautifulSoup")
    st.markdown("- Calculator — arithmetic")

    st.divider()
    st.markdown("**Example queries**")
    
    # Create some quick-start buttons so the user doesn't have to type.
    examples = [
        "Latest AI trends in 2026",
        "What is the current price of gold?",
        "Summarise recent news about SpaceX",
        "What is 15% of 2847?",
        "Who won the most recent Cricket World Cup?",
    ]
    for ex in examples:
        # If the user clicks an example button, we save it to the session state to process later
        if st.button(ex, use_container_width=True):
            st.session_state.pending_query = ex

    st.divider()
    
    # A button to erase the chat history. It just clears our list and reruns the page.
    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# ── Replay chat history ───────────────────────────────────────────────────────
# Because Streamlit refreshes the screen on every interaction, we must loop through 
# our saved message history and print it out to the screen again so it doesn't disappear.
for msg in st.session_state.messages:
    # st.chat_message draws a nice chat bubble (user icon or robot icon based on role)
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        
        # If the message is from the AI and has 'steps', and the user wants to see reasoning,
        # we display the internal steps in a drop-down expander.
        if msg["role"] == "assistant" and msg.get("steps") and st.session_state.show_steps:
            with st.expander("Agent reasoning steps"):
                for i, (action, observation) in enumerate(msg["steps"], 1):
                    st.markdown(f"**Step {i} — {action.tool}**")
                    st.code(action.tool_input, language="text") # show what it sent to the tool
                    st.markdown(f"*Observation:* {str(observation)[:500]}") # show what the tool replied

# ── Handle sidebar example button clicks ─────────────────────────────────────
# We check if an example button from the sidebar was clicked.
# .pop() removes it from the session state so we don't process it twice.
pending = st.session_state.pop("pending_query", None)

# ── Chat input ────────────────────────────────────────────────────────────────
# st.chat_input shows a text box at the bottom of the screen.
# user_input will contain either what the user typed, or the example button they clicked.
user_input = st.chat_input("Ask anything...") or pending

# If there is a question to process:
if user_input:
    # 1. Save the user's question to the chat history
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # 2. Instantly display the user's question on the screen
    with st.chat_message("user"):
        st.markdown(user_input)

    # 3. Create a chat bubble for the AI's upcoming response
    with st.chat_message("assistant"):
        # Show a loading spinner while the AI thinks
        with st.spinner("Searching and thinking..."):
            try:
                # Call our LangGraph agent!
                result = run_agent(user_input, verbose=False)
                
                # Parse the messy dictionary response into clean text and steps
                answer = format_agent_response(result)
                steps = get_intermediate_steps(result)

                # Print the final answer to the screen
                st.markdown(answer)

                # Print the thought process if the toggle is on
                if steps and st.session_state.show_steps:
                    with st.expander("Agent reasoning steps"):
                        for i, (action, observation) in enumerate(steps, 1):
                            st.markdown(f"**Step {i} — {action.tool}**")
                            st.code(action.tool_input, language="text")
                            st.markdown(f"*Observation:* {str(observation)[:500]}")

            except Exception as e:
                # If something crashes (like API failure), catch it so the app doesn't break
                answer = f"Agent error: {e}"
                steps = []
                st.error(answer)

    # 4. Save the AI's final answer and thought process to the chat history 
    # so it stays on screen next time the page refreshes.
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "steps": steps,
    })