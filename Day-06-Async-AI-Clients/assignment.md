# Assignment

Build an async "multi-prompt analyzer" service.

## Tasks

1. Add a new batch endpoint that accepts up to 10 prompts.
2. Use `asyncio.gather` to process them concurrently.
3. Return both the result and the elapsed processing time.

## Stretch Goal

Support two modes: `summarize` and `classify`, then route to different prompt templates.

