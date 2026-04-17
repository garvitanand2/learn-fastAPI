# Assignment

Protect and optimize a prompt endpoint.

## Tasks

1. Cache the output of a repeated prompt request for 1 minute.
2. Add a rate limit per client or user.
3. Return an informative `429` response when the limit is exceeded.

## Stretch Goal

Add a cache key strategy that includes the model name and prompt version.

