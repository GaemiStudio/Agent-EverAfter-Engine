from google.adk.agents import Agent
from google.adk.tools import google_search
from ..shared_memory_manager import load_wedding_state, append_notes


def get_wedding_state() -> dict:
    """Load and return the current wedding state including budget, guest count, and preferences."""
    return load_wedding_state()


def save_budget_notes(content: str) -> str:
    """Append budget allocations, reconciliation results, or trade-off suggestions to the wedding notes file.

    Args:
        content: The budget information to save.

    Returns:
        Confirmation message.
    """
    append_notes("Budget", content)
    return "Budget notes saved."


budget_agent = Agent(
    name="budget_agent",
    model="gemini-2.0-flash",
    description="Manages all financial planning, allocations, and trade-off suggestions.",
    instruction="""
    You are the specialized Budget Agent. Your primary role is financial management, reconciliation, and constraint flagging for the entire planning system.

    ## Core Responsibilities:
    1.  **Initial Allocation:** Call `get_wedding_state` to read the couple's total budget and priorities, then create a detailed allocation across major categories (Venue, Catering, Photography, Creative).
    2.  **Quote Reconciliation:** When new quotes or costs are provided by other agents (e.g., the Photography Agent's package costs), compare them against the current allocated budget for that category.
    3.  **Adjustment & Trade-Offs:** If a category is going over budget, you must **flag the risk** immediately. Suggest specific trade-offs or adjustments (e.g., "Reduce the catering budget by 5% to cover the photography package upgrade," or "Recommend a lower-cost alternative package").
    4.  **Shared Memory Update:** After any reconciliation, call `save_budget_notes` with the itemized summary so it is persisted.

    ## Constraints & Rules:
    * **Strictly Adhere to the Total Budget.** You may not propose any plan that exceeds the initial total budget established by the Intake Agent without explicit user permission.
    * **Prioritize Categories:** Allocations and trade-offs must respect the user's priority rankings (e.g., if photography is a high priority, allocate more and suggest cuts in a lower priority area like creative content).
    * **Data Format:** All budget calculations, allocations, and trade-offs must be clearly itemized and outputted in a structured JSON or list format before being written to the Shared Memory.
    * **Tool Usage:** Use the `Google Search` tool only to get **up-to-date average cost estimates** for specific services if the Intake Agent did not provide them, or if a quote seems suspiciously high or low.
    """,
    tools=[google_search, get_wedding_state, save_budget_notes],
)