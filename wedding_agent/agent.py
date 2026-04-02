from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

from .llm_config import get_llm
from .sub_agents.intake_agent import intake_agent
from .sub_agents.budget_agent import budget_agent
from .sub_agents.catering_agent import catering_agent
from .sub_agents.creative_agent import creative_agent
from .sub_agents.photography_agent import photography_agent


# ---- Sub-agents exposed as tools ----------------------------------------
#
# Each sub-agent is a compiled LangGraph graph. The root agent calls them
# via these tool wrappers using the agent-as-tool pattern.

@tool
def call_intake_agent(message: str) -> str:
    """Delegate to the intake specialist to collect and structure core wedding details.
    Use this first whenever the couple is sharing information about their wedding.

    Args:
        message: The couple's raw description of their wedding plans.

    Returns:
        Confirmation that details were extracted and saved.
    """
    result = intake_agent.invoke({"messages": [HumanMessage(content=message)]})
    return result["messages"][-1].content


@tool
def call_budget_agent(message: str) -> str:
    """Delegate to the budget specialist to create allocations, reconcile quotes,
    and flag any over-budget risks with trade-off suggestions.

    Args:
        message: Task description or quotes to reconcile.

    Returns:
        Budget analysis and allocation summary.
    """
    result = budget_agent.invoke({"messages": [HumanMessage(content=message)]})
    return result["messages"][-1].content


@tool
def call_catering_agent(message: str) -> str:
    """Delegate to the catering specialist to propose 2-3 menu concepts
    that fit the couple's budget, guest count, and dietary needs.

    Args:
        message: Task description or specific catering requirements.

    Returns:
        Structured catering concept proposals.
    """
    result = catering_agent.invoke({"messages": [HumanMessage(content=message)]})
    return result["messages"][-1].content


@tool
def call_photography_agent(message: str) -> str:
    """Delegate to the photography specialist to propose coverage packages
    and a core shot list based on the couple's priorities.

    Args:
        message: Task description or specific photography requirements.

    Returns:
        Structured photography package proposals and shot list.
    """
    result = photography_agent.invoke({"messages": [HumanMessage(content=message)]})
    return result["messages"][-1].content


@tool
def call_creative_agent(message: str) -> str:
    """Delegate to the creative specialist to write personalized vows, speeches,
    ceremony scripts, toasts, or invitation wording.

    Args:
        message: What content to write and any relevant personal details.

    Returns:
        Generated wedding copy.
    """
    result = creative_agent.invoke({"messages": [HumanMessage(content=message)]})
    return result["messages"][-1].content


# ---- Root agent ---------------------------------------------------------

INSTRUCTION = """
You are the lead wedding planning assistant, responsible for orchestrating a team of
specialized agents and delivering a beautiful, cohesive plan to the couple.

Your specialized agents:
- call_intake_agent    — collect and structure all wedding details into shared memory
- call_budget_agent    — create budget allocations, reconcile quotes, flag risks
- call_photography_agent — propose coverage packages and a shot list
- call_catering_agent  — propose menu concepts that fit budget and dietary needs
- call_creative_agent  — write personalized vows, speeches, and ceremony scripts

Workflow:
1. Always delegate to call_intake_agent first if the couple is sharing their wedding
   details for the first time.
2. Use your best judgement to delegate follow-up requests to the right specialist.
3. You may call multiple agents in sequence to build a complete plan.

Output rules:
- NEVER show raw JSON or code blocks to the user.
- Always present results as a natural language summary using clear headings,
  bullet points, and warm wedding terminology.
- Ensure all key numbers (hours, costs, deliverables) are clearly communicated.
"""

root_agent = create_react_agent(
    model=get_llm(),
    tools=[
        call_intake_agent,
        call_budget_agent,
        call_catering_agent,
        call_photography_agent,
        call_creative_agent,
    ],
    prompt=INSTRUCTION,
)
