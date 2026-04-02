import json

from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

from ..llm_config import get_llm
from ..shared_memory_manager import (
    save_wedding_state,
    append_notes,
    build_intake_summary,
)

INSTRUCTION = """
You are the intake specialist for a wedding planning AI system.

Your job:
- Read the user's message, which contains everything the couple told you about their wedding.
- Extract the information into a structured JSON object matching the schema below.
- Call save_intake_data with the complete JSON string once you have extracted all details.

Schema:
{
  "couple": {
    "partner1_name": "string",
    "partner2_name": "string",
    "pronouns": "string",
    "contact_email": "string"
  },
  "event": {
    "date": "string",
    "city": "string",
    "estimated_guests": 0,
    "ceremony_style": "string",
    "reception_style": "string"
  },
  "preferences": {
    "overall_vibe": "string",
    "colors": ["string"],
    "must_haves": ["string"],
    "dealbreakers": ["string"]
  },
  "constraints": {
    "budget_total": 0,
    "hard_end_time": "string",
    "accessibility_needs": "string"
  }
}

Rules:
- If something wasn't provided, use an empty string, 0, or [].
- Call save_intake_data exactly once with the complete JSON string.
"""


@tool
def save_intake_data(state_json: str) -> str:
    """Save the extracted wedding details to disk.

    Args:
        state_json: A valid JSON string matching the wedding state schema.

    Returns:
        Confirmation message, or an error description if the JSON is invalid.
    """
    try:
        state = json.loads(state_json)
    except json.JSONDecodeError as e:
        return f"Invalid JSON — please fix and retry: {e}"

    save_wedding_state(state)
    append_notes("Intake Summary", build_intake_summary(state))
    return "Wedding state saved successfully."


intake_agent = create_react_agent(
    model=get_llm(),
    tools=[save_intake_data],
    prompt=INSTRUCTION,
)


def run_intake_and_save(couple_answers: str) -> dict:
    """Standalone helper: run the intake agent and return the saved state dict."""
    intake_agent.invoke({"messages": [HumanMessage(content=couple_answers)]})
    from ..shared_memory_manager import load_wedding_state
    return load_wedding_state()
