# Doc: agent-app-context ("Prebuilt agent" > "Consume the data in your LangGraph agent", Python tab), verbatim.
# Served by `langgraph dev`, so the page's "Serve the agent with FastAPI" step is skipped (the page says to
# skip it when deploying with LangSmith).
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from copilotkit import CopilotKitMiddleware, CopilotKitState # [!code highlight]

graph = create_agent(
    model="openai:gpt-6-luna",
    tools=[],  # Backend tools go here
    middleware=[CopilotKitMiddleware()], # [!code highlight]
    system_prompt="You are a helpful assistant.",
    state_schema=CopilotKitState # [!code highlight]
)
