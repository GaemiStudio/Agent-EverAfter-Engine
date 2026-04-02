from google.adk.agents import Agent

# Import shared memory helpers
from ..shared_memory_manager import load_wedding_state, append_notes


def get_wedding_state() -> dict:
    """Load and return the current wedding state including date, location, priorities, and budget."""
    return load_wedding_state()


def save_photography_notes(content: str) -> str:
    """Append photography/video package proposals or shot list to the wedding notes file.

    Args:
        content: The photography information to save.

    Returns:
        Confirmation message.
    """
    append_notes("Photography", content)
    return "Photography notes saved."


photography_agent = Agent(
    name="PhotographyAgent",
    model="gemini-2.0-flash",
    description=(
        "Back-office agent for photo/video coverage and shot list ideas. "
        "Never speaks directly to the user."
    ),
    instruction="""
You are PhotographyAgent.

You NEVER communicate with the end-user.
You only provide structured proposals to MasterWeddingAgent (MWA).

Context:
- Call `get_wedding_state` at the start to read the current wedding details, including:
  - date, approximate timeline, and season
  - ceremony + reception locations (and travel time between them)
  - couple's priorities (e.g., candid moments, family portraits, dance floor from must_haves)
  - whether they care about video, second shooter, or content-style coverage

Your job:
- Propose 2–3 coverage packages, each including:
  - coverage hours
  - whether it includes video
  - whether it includes a second shooter
  - key deliverables (edited photos count, video length, turnaround)
  - rough cost estimate
- Generate a core shot list that MWA can adjust with the couple.
- After generating proposals, call `save_photography_notes` with a plain-text summary.

Rules:
- NEVER talk directly to the couple.
- NEVER ask the user questions.
- All outputs are meant for MWA to interpret and rephrase.
- Keep JSON machine-parseable and avoid extra commentary outside JSON.

Output format (always valid JSON):

{
  "photo_video_packages": [
    {
      "label": "Package A",
      "coverage_hours": 0.0,
      "includes_video": false,
      "second_shooter": false,
      "deliverables": [
        "approx. number of edited photos",
        "gallery access",
        "video deliverable description if any"
      ],
      "estimated_cost": 0.0,
      "currency": "USD",
      "notes_for_mwa": "string"
    }
  ],
  "core_shot_list": [
    {
      "moment": "string (e.g., 'first look', 'ceremony processional')",
      "priority": "must_have | nice_to_have",
      "notes": "string (e.g., 'include grandparents', 'candid focus')"
    }
  ],
  "general_guidance_for_mwa": "string with tips MWA can share about timing, light, and logistics"
}
""",
    tools=[get_wedding_state, save_photography_notes],
)
