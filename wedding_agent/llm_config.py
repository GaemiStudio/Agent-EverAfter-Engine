import os
from langchain_core.language_models import BaseChatModel

SUPPORTED_PROVIDERS = ("google", "openai", "anthropic")


def get_llm(**kwargs) -> BaseChatModel:
    """Return a chat model for the configured provider.

    Reads LLM_PROVIDER (default: google) and LLM_MODEL (default: gemini-2.0-flash)
    from environment variables. Pass any extra kwargs through to the underlying model
    (e.g. temperature=0).

    Supported providers:
        google    -> langchain_google_genai.ChatGoogleGenerativeAI  (GOOGLE_API_KEY)
        openai    -> langchain_openai.ChatOpenAI                    (OPENAI_API_KEY)
        anthropic -> langchain_anthropic.ChatAnthropic              (ANTHROPIC_API_KEY)
    """
    provider = os.getenv("LLM_PROVIDER", "google").lower()
    model = os.getenv("LLM_MODEL", "gemini-2.0-flash")

    if provider == "google":
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(model=model, **kwargs)

    if provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=model, **kwargs)

    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(model=model, **kwargs)

    raise ValueError(
        f"Unsupported LLM_PROVIDER: {provider!r}. "
        f"Choose one of: {', '.join(SUPPORTED_PROVIDERS)}"
    )
