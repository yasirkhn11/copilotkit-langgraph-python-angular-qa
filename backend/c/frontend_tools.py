# Doc: human-in-the-loop, "frontend_tools.py" block (the agent the HITL frontend tools run on), verbatim.
# CHANGED: also serves the WebMCP page, whose snippet runs "inside your existing CopilotKitProvider" and needs an agent that receives frontend tools.
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from copilotkit import CopilotKitMiddleware
graph = create_agent(
    model=ChatOpenAI(reasoning_effort="none", model="gpt-6-luna"),
    tools=[],
    middleware=[CopilotKitMiddleware()],
    system_prompt="You are a helpful, concise assistant.",
)
