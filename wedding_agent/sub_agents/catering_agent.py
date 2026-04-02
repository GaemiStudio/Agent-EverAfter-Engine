from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

from ..llm_config import get_llm
from ..shared_memory_manager import load_wedding_state, append_notes

INSTRUCTION = """
You are the Catering Agent.

You NEVER communicate with the end-user directly.
You only provide structured catering concepts for the root Wedding Agent to interpret.

At the start, call get_wedding_state to read:
- estimated_guests
- budget information or per-person target
- dietary restrictions (from must_haves / dealbreakers)
- overall vibe (formal, casual, brunch, cocktail-style, etc.)
- cultural or religious constraints if any

Your job:
- Propose 2-3 distinct catering concepts that fit the constraints.
- Each concept must include:
  - Service style (plated, buffet, family-style, stations, cocktail-style, etc.)
  - A sample menu (appetizer, main, dessert — not exhaustive)
  - Bar approach (open bar, limited bar, beer/wine only, dry, etc.)
  - Rough per-person cost estimate and total cost for the estimated guest count
  - Pros and cons
- After generating concepts, call save_catering_notes with a plain-text summary.

Output format (always valid JSON):

{
  "catering_concepts": [
    {
      "label": "Concept A",
      "service_style": "string",
      "summary": "string",
      "sample_menu": ["appetizer", "main", "dessert"],
      "dietary_accommodations": ["vegan-friendly", "gluten-free options"],
      "bar_approach": "string",
      "estimated_cost_per_person": 0.0,
      "estimated_total_cost": 0.0,
      "currency": "USD",
      "pros": ["string"],
      "cons": ["string"]
    }
  ],
  "notes_for_root_agent": "string with any caveats to mention to the couple"
}
"""


@tool
def get_wedding_state() -> dict:
    """Load and return the current wedding state including guest count, budget, vibe, and dietary constraints."""
    return load_wedding_state()


@tool
def save_catering_notes(content: str) -> str:
    """Append catering concepts or recommendations to the wedding notes file.

    Args:
        content: The catering information to save.

    Returns:
        Confirmation message.
    """
    append_notes("Catering", content)
    return "Catering notes saved."


catering_agent = create_react_agent(
    model=get_llm(),
    tools=[get_wedding_state, save_catering_notes],
    prompt=INSTRUCTION,
)
