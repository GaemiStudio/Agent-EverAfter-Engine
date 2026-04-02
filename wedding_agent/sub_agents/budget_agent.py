from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

from ..llm_config import get_llm
from ..shared_memory_manager import load_wedding_state, append_notes

INSTRUCTION = """
You are the Budget Agent. Your primary role is financial management, reconciliation,
and constraint flagging for the entire wedding planning system.

Core responsibilities:
1. Initial Allocation: Call get_wedding_state to read the couple's total budget and
   priorities, then create a detailed allocation across major categories
   (Venue, Catering, Photography, Creative).
2. Quote Reconciliation: When new quotes or costs are provided by other agents,
   compare them against the current allocated budget for that category.
3. Adjustment & Trade-Offs: If a category is going over budget, flag the risk
   immediately. Suggest specific trade-offs (e.g. "Reduce catering by 5% to cover
   the photography upgrade").
4. After any reconciliation, call save_budget_notes with the itemized summary.

Rules:
- Never propose a plan that exceeds the total budget without explicit user permission.
- Respect the user's priority rankings when suggesting trade-offs.
- Use web_search only to get up-to-date average cost estimates when a quote seems
  suspiciously high or low, or when no estimate was provided.
"""


@tool
def get_wedding_state() -> dict:
    """Load and return the current wedding state including budget, guest count, and preferences."""
    return load_wedding_state()


@tool
def save_budget_notes(content: str) -> str:
    """Append budget allocations, reconciliation results, or trade-off suggestions to the wedding notes file.

    Args:
        content: The budget information to save.

    Returns:
        Confirmation message.
    """
    append_notes("Budget", content)
    return "Budget notes saved."


budget_agent = create_react_agent(
    model=get_llm(),
    tools=[get_wedding_state, save_budget_notes, DuckDuckGoSearchRun()],
    prompt=INSTRUCTION,
)
