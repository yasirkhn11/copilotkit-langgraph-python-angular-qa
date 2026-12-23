# Doc: human-in-the-loop/governed-actions, "Inline approval with useInterrupt", agent.py (the send_email
# tool), verbatim. The page shows the tool only.
import hashlib
import json

from langchain_core.tools import tool
from langgraph.types import interrupt


def deliver_email(to: str, subject: str, body: str) -> None:  # ADDED: "your own email client" (not on the page); prints instead of sending
    print(f"[deliver_email] to={to!r} subject={subject!r}")


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Send an email. The user must approve it first."""
    arguments = {"to": to, "subject": subject, "body": body}
    action = {
        # Derive the id from the arguments: LangGraph runs the tool again on resume.
        "id": hashlib.sha256(json.dumps(arguments, sort_keys=True).encode()).hexdigest()[:16],
        "summary": f"Send an email to {to}",
        "tool": "send_email",
        "reference": "policy:outbound-email",
        "verdict": "require_approval",
        "arguments": arguments,
    }
    response = interrupt({"action": action})
    if (
        isinstance(response, dict)
        and response.get("approved")
        and response.get("actionId") == action["id"]
        and response.get("reference") == action["reference"]
    ):
        deliver_email(to, subject, body)  # your own email client
        return f"Email sent to {to}."
    return "The user did not approve this action. The email was not sent."


# ADDED: the page builds no agent around the tool; the same create_agent + CopilotKitMiddleware shape the
# HITL pages use, with send_email as its tool.
from langchain.agents import create_agent  # ADDED
from langchain_openai import ChatOpenAI  # ADDED
from copilotkit import CopilotKitMiddleware  # ADDED

graph = create_agent(  # ADDED
    model=ChatOpenAI(reasoning_effort="none", model="gpt-6-luna"),
    tools=[send_email],
    middleware=[CopilotKitMiddleware()],
    system_prompt="You are a helpful, concise assistant. When the user asks you to send an email, call send_email.",
)
