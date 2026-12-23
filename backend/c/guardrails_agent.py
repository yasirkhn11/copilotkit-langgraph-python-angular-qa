# Doc: guardrails, agent.py ("Start with the built-in PII middleware"), verbatim except the tagged lines, with
# the page's "Ordering against CopilotKitMiddleware" list (InputFirewall, OutputFirewall first) in front.
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain.agents.middleware import PIIMiddleware
from copilotkit import CopilotKitMiddleware
from guardrails import InputFirewall, OutputFirewall  # CHANGED: the ordering snippet uses these from guardrails.py
agent = create_agent(
    model=ChatOpenAI(model="gpt-6-luna", reasoning_effort="none"),
    tools=[],  # CHANGED: doc `tools=[...]` (a placeholder; the literal Ellipsis raises ValueError: The first argument must be a string or a callable with a __name__)
    middleware=[
        InputFirewall(),        # outermost: screens before anything else runs  (doc ordering snippet)
        OutputFirewall(),       # sees the final response last                  (doc ordering snippet)
        # Redact emails the user sends in.
        PIIMiddleware("email", strategy="redact"),
        # Mask card numbers wherever they appear, including in tool results.
        PIIMiddleware(
            "credit_card",
            strategy="mask",
            apply_to_output=True,
            apply_to_tool_results=True,
        ),
        # Refuse outright if an API key shows up.
        PIIMiddleware("api_key", detector=r"sk-[a-zA-Z0-9]{32}", strategy="block"),
        CopilotKitMiddleware(),
    ],
)

graph = agent  # CHANGED: langgraph.json loads `graph`; the page names it `agent`
