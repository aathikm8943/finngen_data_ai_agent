from typing import Annotated, Any, Dict, List, TypedDict

from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage


class AgentState(TypedDict):
    """
    State shared across the LangGraph workflow.
    """

    # Conversation history
    messages: Annotated[List[BaseMessage], add_messages]

    # Original user query
    question: str

    # Tool selected by router
    selected_tool: str

    # Tool input arguments
    tool_input: Dict[str, Any]

    # Raw output from FinnGenAnalytics
    tool_result: Any

    # Final LLM response
    answer: str