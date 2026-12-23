# ADDED: the Sub-agents page's subagents.py imports `from src.agents._header_forwarding_middleware import
# HeaderForwardingMiddleware`, a module the page never shows or links (ModuleNotFoundError: No module named
# 'src' as published). No-op stand-in: the page says it only forwards x-* test headers to the sub-agents.
from langchain.agents.middleware import AgentMiddleware


class HeaderForwardingMiddleware(AgentMiddleware):  # ADDED: does nothing
    pass
