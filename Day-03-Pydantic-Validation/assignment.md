# Assignment

Build a validation layer for an LLM request API.

## Tasks

1. Create a request model with fields like `system_prompt`, `user_prompt`, `temperature`, and `max_tokens`.
2. Add custom validation to reject prompts that are too vague or too short.
3. Return a typed response model that includes a model name, token estimate, and request status.

## Stretch Goal

Add a `priority` field with allowed values such as `low`, `normal`, and `urgent`.

