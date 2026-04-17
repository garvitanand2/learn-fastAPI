# Assignment

Build a configurable LLM gateway endpoint.

## Tasks

1. Add settings for `provider_name`, `request_timeout`, and `max_prompt_length`.
2. Inject those settings into a service class.
3. Add header-based multi-tenant context such as `x-user-id` or `x-team-id`.

## Stretch Goal

Create two service dependencies: one for text generation and one for embeddings.
