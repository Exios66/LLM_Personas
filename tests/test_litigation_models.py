"""Regression tests for the OpenRouter model list (issue #128: missing commas)."""

from __future__ import annotations

from litigation.models import OPENROUTER_MODELS, _free_only


def test_each_model_id_is_a_single_provider_slash_model() -> None:
    # A missing comma silently concatenates two IDs into one bogus string,
    # e.g. "nvidia/...:free" "qwen/..." -> "nvidia/...:freeqwen/...".
    for model in OPENROUTER_MODELS:
        assert model.count("/") == 1, model
        assert model.count(":free") <= 1, model
        if ":free" in model:
            assert model.endswith(":free"), model


def test_model_list_has_no_duplicates() -> None:
    assert len(OPENROUTER_MODELS) == len(set(OPENROUTER_MODELS))


def test_free_only_filters_paid_models() -> None:
    free = _free_only(OPENROUTER_MODELS)
    assert "openrouter/aurora-alpha" not in free
    assert len(free) == len(OPENROUTER_MODELS) - 1
