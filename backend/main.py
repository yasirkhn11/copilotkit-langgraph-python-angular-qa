# HARNESS: the Angular quickstart (docs.copilotkit.ai/angular/langgraph-python) shows no LangGraph agent.
# This is main.py from the React LangGraph quickstart (docs.copilotkit.ai/langgraph-python/quickstart, FastAPI tab),
# verbatim apart from the port: the agent for Angular pages that show no backend of their own. Port 8381.
import os

# [!code highlight:2]
from dotenv import load_dotenv
from ag_ui_langgraph import add_langgraph_fastapi_endpoint
from copilotkit import LangGraphAGUIAgent
from fastapi import FastAPI
from langgraph.graph import END, START, MessagesState, StateGraph
from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
import uvicorn
load_dotenv()

async def mock_llm(state: MessagesState):
  model = ChatOpenAI(model="gpt-6-luna", reasoning_effort="none")
  system_message = SystemMessage(content="You are a helpful assistant.")
  response = await model.ainvoke(
    [
      system_message,
      *state["messages"],
    ]
  )
  return {"messages": response}


graph = StateGraph(MessagesState)
graph.add_node(mock_llm)
graph.add_edge(START, "mock_llm")
graph.add_edge("mock_llm", END)
graph = graph.compile(
  checkpointer=MemorySaver()
)

app = FastAPI()

# [!code highlight:9]
add_langgraph_fastapi_endpoint(
  app=app,
  agent=LangGraphAGUIAgent(
    name="sample_agent",
    description="An example agent to use as a starting point for your own agent.",
    graph=graph,
  ),
  path="/",
)

def main():
  """Run the uvicorn server."""
  uvicorn.run(
    "main:app",
    host="0.0.0.0",
    port=8381,  # CHANGED: doc port 8123 -> harness port 8381 (never 8000)
    reload=True,
  )

if __name__ == "__main__":
  main()
