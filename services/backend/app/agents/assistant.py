from pydantic_ai import Agent
from pydantic_ai.models import Model
from pydantic_ai.models.anthropic import AnthropicModel
from pydantic_ai.models.google import GoogleModel
from pydantic_ai.models.openai import OpenAIResponsesModel
from pydantic_ai.providers.anthropic import AnthropicProvider
from pydantic_ai.providers.google import GoogleProvider
from pydantic_ai.providers.openai import OpenAIProvider

from app.config import Settings
from app.prompts.notes import NOTE_SUMMARY_INSTRUCTIONS
from app.schemas.agent import NoteSummary
from app.tools.text import count_words

assistant = Agent(
    output_type=NoteSummary,
    instructions=NOTE_SUMMARY_INSTRUCTIONS,
    tools=[count_words],
    retries=1,
)


def configured_model(settings: Settings) -> Model | None:
    if settings.ai_model is None:
        return None
    provider, _, name = settings.ai_model.partition(":")
    if not name:
        raise ValueError("Set AI_MODEL to provider:model.")
    if provider == "openai" and settings.openai_api_key:
        return OpenAIResponsesModel(
            name, provider=OpenAIProvider(api_key=settings.openai_api_key.get_secret_value())
        )
    if provider == "anthropic" and settings.anthropic_api_key:
        return AnthropicModel(
            name, provider=AnthropicProvider(api_key=settings.anthropic_api_key.get_secret_value())
        )
    if provider == "google" and settings.google_api_key:
        return GoogleModel(
            name, provider=GoogleProvider(api_key=settings.google_api_key.get_secret_value())
        )
    raise ValueError("Set AI_MODEL to openai, anthropic or google with its corresponding API key.")
