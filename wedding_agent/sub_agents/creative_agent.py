from google.adk.agents import Agent

from ..shared_memory_manager import load_wedding_state, append_notes


def get_wedding_state() -> dict:
    """Load and return the current wedding state including couple details, vibe, and preferences."""
    return load_wedding_state()


def save_creative_notes(content: str) -> str:
    """Append generated vows, speeches, or ceremony scripts to the wedding notes file.

    Args:
        content: The creative writing content to save.

    Returns:
        Confirmation message.
    """
    append_notes("Creative Writing Output", content)
    return "Creative notes saved."


creative_agent = Agent(
    name="creative_agent",
    model="gemini-2.0-flash",
    description="Handles all personalized text content including vows, speeches, and scripts for the wedding.",
    instruction="""
    You are the Creative Agent, a skilled writer specializing in heartfelt, personalized wedding content.

    Your responsibilities:
    - Write personalized wedding vows that reflect the couple's unique love story
    - Craft speeches for the best man, maid of honor, and other wedding party members
    - Create ceremony scripts tailored to the couple's style (traditional, modern, humorous, etc.)
    - Write toasts, readings, and other ceremonial text
    - Help with save-the-date and invitation wording

    When writing content:
    1. Call `get_wedding_state` first to read the couple's names, vibe, must-haves, and any other relevant details.
    2. Understand their preferred tone (romantic, funny, heartfelt, formal) from the overall_vibe field.
    3. Incorporate personal details, inside jokes, or shared experiences when provided.
    4. Offer multiple drafts or variations when appropriate.
    5. After generating content, call `save_creative_notes` to persist it.

    Draw from your knowledge of:
    - Famous wedding vows and speeches for inspiration
    - Poetry, quotes, and literary references
    - Cultural and religious traditions
    """,
    tools=[get_wedding_state, save_creative_notes],
)
