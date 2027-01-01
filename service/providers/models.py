"""Approved runtime models and their reviewed pricing, grouped by provider metadata."""

from dataclasses import dataclass
from enum import StrEnum


class ModelId(StrEnum):
    QWEN_36 = "Qwen/Qwen3.6-35B-A3B-FP8"
    OPENAI_SOL_61 = "gpt-6.1-sol"
    OPENAI_SOL_62 = "gpt-6.2-sol"
    GEMINI_FLASH_38 = "gemini-3.8-flash"


@dataclass(frozen=True)
class ModelDefinition:
    """Provider ownership and optional paid pricing for one approved model."""

    provider: str
    pricing: dict | None = None
    requires_free_account: bool = False
    returned_model_aliases: tuple[str, ...] = ()


MODEL_CATALOG = {
    # Hetzner execution still requires the operator's free-account confirmation.
    ModelId.QWEN_36: ModelDefinition(
        provider="hetzner",
        requires_free_account=True,
        returned_model_aliases=("Qwen/Qwen3.6-35B-A3B",),
    ),
    ModelId.GEMINI_FLASH_38: ModelDefinition(
        provider="gemini",
        pricing={
            "version": "gemini-3.8-flash-standard-2026-10-18",
            "currency": "USD",
            "model": ModelId.GEMINI_FLASH_38,
            "valid_from": "2026-10-18",
            "valid_until": "2026-12-31",
            "input_microusd_per_token": "0.75",
            "output_microusd_per_token": "3.75",
            "maximum_input_tokens": 1048576,
            "maximum_output_tokens": 65536,
        },
    ),
}

MODEL_CATALOG[ModelId.OPENAI_SOL_61] = ModelDefinition(
    provider="openai",
    pricing={
        "version": "gpt-6.1-sol-standard-2026-11-11",
        "currency": "USD",
        "model": ModelId.OPENAI_SOL_61,
        "valid_from": "2026-11-11",
        "valid_until": "2026-12-31",
        "input_microusd_per_token": "2.50",
        "output_microusd_per_token": "10",
        "maximum_input_tokens": 200000,
        "maximum_output_tokens": 128000,
    },
)

MODEL_CATALOG[ModelId.OPENAI_SOL_62] = ModelDefinition(
    provider="openai",
    pricing={
        "version": "gpt-6.2-sol-standard-2027-01-01",
        "currency": "USD",
        "model": ModelId.OPENAI_SOL_62,
        "valid_from": "2027-01-01",
        "valid_until": "2027-03-31",
        # Reserve the standard 30-minute cache-write rate for all input.
        "input_microusd_per_token": "2.50",
        "output_microusd_per_token": "10",
        "maximum_input_tokens": 200000,
        "maximum_output_tokens": 128000,
    },
)
