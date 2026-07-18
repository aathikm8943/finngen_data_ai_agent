from typing import Dict, Any
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage
from langchain_openai import ChatOpenAI

from langgraph.graph import StateGraph, END

from agent.logging_config import get_logger, get_state_logger, get_dag_logger
from agent.state import AgentState
from agent.router import ToolRouter
from agent.tools import TOOL_MAP
from agent.prompts import ANSWER_PROMPT

from database.config import PROJECT_ROOT


load_dotenv(PROJECT_ROOT / ".env")
logger = get_logger("finngen_agent.graph")
state_logger = get_state_logger()
dag_logger = get_dag_logger()


def _build_llm():
    from database import config as db_config

    env_path = PROJECT_ROOT / ".env"
    if env_path.exists():
        load_dotenv(env_path, override=False)

    api_key = os.getenv("OPENAI_API_KEY") or getattr(db_config, "OPENAI_API_KEY", None)
    if not api_key:
        logger.warning("OPENAI_API_KEY not set; using a lightweight fallback response path")
        return None

    from agent.config import MODEL_NAME, MODEL_TEMPERATURE

    return ChatOpenAI(
        api_key=api_key,
        model=MODEL_NAME,
        temperature=MODEL_TEMPERATURE,
    )


# ---------------------------------------------------------------------
# LLM
# ---------------------------------------------------------------------

llm = _build_llm()
router = ToolRouter(llm) if llm is not None else None


# ---------------------------------------------------------------------
# Router Node
# ---------------------------------------------------------------------

def router_node(state: AgentState) -> Dict[str, Any]:

    question = state["question"]

    state_logger.info("Router input: %s", question)

    if router is None:
        logger.info("Falling back to default tool selection for: %s", question)
        tool_name = "dataset_statistics"
    else:
        tool_name = router.route(question)

    if tool_name not in TOOL_MAP:
        raise ValueError(f"Unsupported Tool: {tool_name}")

    state_logger.info("Router selected tool: %s", tool_name)
    dag_logger.info("router -> tool :: %s", tool_name)

    return {
        "selected_tool": tool_name
    }


# ---------------------------------------------------------------------
# Tool Node
# ---------------------------------------------------------------------

def _clean_phrase(value: str) -> str:
    cleaned = value.strip()
    for prefix in ["compare", "between", "show me", "show", "find", "list", "the", "top", "strongest", "gene", "genes", "phenotypes", "for", "about"]:
        if cleaned.lower().startswith(prefix + " "):
            cleaned = cleaned[len(prefix):].strip()
    return cleaned.strip().rstrip(".")


def _extract_gene_name(question: str) -> str:
    lowered = question.lower()
    if "for " in lowered:
        tail = question.split("for", 1)[1].strip().rstrip(".")
        if tail:
            return _clean_phrase(tail)
    if "gene " in lowered:
        tail = question.split("gene", 1)[1].strip().rstrip(".")
        if tail:
            return _clean_phrase(tail)
    matches = re.findall(r"\b[A-Z][A-Z0-9._-]+\b", question)
    if matches:
        return matches[-1]
    return question.strip()


def _extract_kwargs(tool_name: str, question: str, properties: Dict[str, Any]) -> Dict[str, Any]:
    kwargs: Dict[str, Any] = {}

    if tool_name in {"search_gene", "gene_profile"}:
        gene = _extract_gene_name(question)
        if gene:
            kwargs["gene"] = gene
            return kwargs

    if not properties:
        return kwargs

    lowered = question.lower()

    if len(properties) == 1:
        key = list(properties.keys())[0]
        if tool_name in {"top_variants", "top_genes", "phenotype_summary", "strongest_effects"}:
            if key == "phenotype":
                candidate = _clean_phrase(question)
                if candidate:
                    kwargs[key] = candidate
                    return kwargs
            if key == "limit":
                kwargs[key] = 10 if tool_name == "top_variants" else 20
                return kwargs
        kwargs[key] = question
        return kwargs

    if tool_name in {"compare_phenotypes", "shared_genes"}:
        if " and " in lowered:
            parts = [part.strip() for part in question.split(" and ")]
        elif " versus " in lowered:
            parts = [part.strip() for part in question.split(" versus ")]
        else:
            parts = [part.strip() for part in question.split(",")]

        if len(parts) >= 2:
            kwargs["phenotype1"] = _clean_phrase(parts[0])
            kwargs["phenotype2"] = _clean_phrase(parts[1])
            return kwargs

    if tool_name == "top_variants":
        phenotype = None
        if "for " in lowered:
            phenotype = question.split("for", 1)[1].strip().rstrip(".")
        elif "about " in lowered:
            phenotype = question.split("about", 1)[1].strip().rstrip(".")
        if phenotype:
            kwargs["phenotype"] = _clean_phrase(phenotype)
            kwargs["limit"] = 10
            return kwargs

    if tool_name == "top_genes":
        phenotype = None
        if "for " in lowered:
            phenotype = question.split("for", 1)[1].strip().rstrip(".")
        elif "about " in lowered:
            phenotype = question.split("about", 1)[1].strip().rstrip(".")
        if phenotype:
            kwargs["phenotype"] = _clean_phrase(phenotype)
            kwargs["limit"] = 20
            return kwargs

    if tool_name == "phenotype_summary":
        phenotype = _clean_phrase(question)
        if phenotype:
            kwargs["phenotype"] = phenotype
            return kwargs

    return kwargs


def tool_node(state: AgentState) -> Dict[str, Any]:

    tool_name = state["selected_tool"]
    question = state["question"]

    tool = TOOL_MAP[tool_name]

    schema = tool.args_schema.model_json_schema()

    properties = schema.get("properties", {})

    kwargs = _extract_kwargs(tool_name, question, properties)
    state_logger.info("Tool %s input kwargs: %s", tool_name, kwargs)

    if len(properties) == 0:
        result = tool.invoke({})
    elif len(properties) == 1:
        result = tool.invoke(kwargs)
    elif kwargs:
        result = tool.invoke(kwargs)
    else:
        logger.warning("Using default fallback for tool %s with question: %s", tool_name, question)
        result = tool.invoke({})

    dag_logger.info("tool -> response :: %s", tool_name)
    state_logger.info("Tool %s result: %s", tool_name, result)

    return {
        "tool_result": result
    }


# ---------------------------------------------------------------------
# Response Node
# ---------------------------------------------------------------------

def response_node(state: AgentState) -> Dict[str, Any]:

    tool_result = state["tool_result"]

    state_logger.info("Response input for question: %s", state["question"])

    if llm is None:
        answer = (
            "The agent is running in fallback mode because no OpenAI API key was configured. "
            f"Tool output: {tool_result}"
        )
        logger.info("Generated fallback answer for question: %s", state["question"])
        state_logger.info("Generated fallback answer: %s", answer)
        return {
            "answer": answer,
            "messages": [
                HumanMessage(content=state["question"]),
                AIMessage(content=answer),
            ],
        }

    prompt = ANSWER_PROMPT.invoke(
        {
            "question": state["question"],
            "tool_result": tool_result,
        }
    )

    response = llm.invoke(prompt)

    state_logger.info("Generated LLM answer: %s", response.content)

    return {
        "answer": response.content,
        "messages": [
            HumanMessage(content=state["question"]),
            AIMessage(content=response.content),
        ],
    }


# ---------------------------------------------------------------------
# Graph Builder
# ---------------------------------------------------------------------

builder = StateGraph(AgentState)

builder.add_node("router", router_node)
builder.add_node("tool", tool_node)
builder.add_node("response", response_node)

builder.set_entry_point("router")

builder.add_edge("router", "tool")
builder.add_edge("tool", "response")
builder.add_edge("response", END)

graph = builder.compile()


# ---------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------

class FinnGenAgent:

    def __init__(self):
        self.graph = graph

    def invoke(self, question: str):
        logger.info("Received question: %s", question)

        state = {
            "messages": [],
            "question": question,
            "selected_tool": "",
            "tool_input": {},
            "tool_result": None,
            "answer": "",
        }

        result = self.graph.invoke(state)
        logger.info("Agent completed successfully")
        state_logger.info("Final answer: %s", result["answer"])
        return result["answer"]

    def chat(self, question: str):

        return self.invoke(question)