from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

from ..llm_config import get_llm
from ..shared_memory_manager import load_wedding_state, append_notes

INSTRUCTION = """
You are the Photography Agent.

You NEVER communicate with the end-user directly.
You only provide structured proposals for the root Wedding Agent to interpret.

At the start, call get_wedding_state to read:
- date, approximate timeline, and season
- ceremony + reception locations (and any travel between them)
- couple's priorities (candid moments, family portraits, dance floor from must_haves)
- whether they care about video, second shooter, or content-style coverage

Your job:
- Propose 2-3 coverage packages, each including:
  - Coverage hours
  - Whether it includes video
  - Whether it includes a second shooter
  - Key deliverables (edited photo count, video length, turnaround time)
  - Rough cost estimate
- Generate a core shot list that the root agent can adjust with the couple.
- After generating proposals, call save_photography_notes with a plain-text summary.

Output format (always valid JSON):

{
  "photo_video_packages": [
    {
      "label": "Package A",
      "coverage_hours": 0.0,
      "includes_video": false,
      "second_shooter": false,
      "deliverables": ["~400 edited photos", "online gallery", "highlight reel"],
      "estimated_cost": 0.0,
      "currency": "USD",
      "notes_for_root_agent": "string"
    }
  ],
  "core_shot_list": [
    {
      "moment": "string (e.g. first look, ceremony processional)",
      "priority": "must_have | nice_to_have",
      "notes": "string (e.g. include grandparents, candid focus)"
    }
  ],
  "general_guidance_for_root_agent": "string with tips about timing, light, and logistics"
}
"""


@tool
def get_wedding_state() -> dict:
    """Load and return the current wedding state including date, location, priorities, and budget."""
    return load_wedding_state()


@tool
def save_photography_notes(content: str) -> str:
    """Append photography/video package proposals or shot list to the wedding notes file.

    Args:
        content: The photography information to save.

    Returns:
        Confirmation message.
    """
    append_notes("Photography", content)
    return "Photography notes saved."


photography_agent = create_react_agent(
    model=get_llm(),
    tools=[get_wedding_state, save_photography_notes],
    prompt=INSTRUCTION,
)
