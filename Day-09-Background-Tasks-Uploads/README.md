# Day 09: Background Tasks And File Uploads

## What You Will Learn

- How to accept uploaded files
- How to process work after returning a response
- How to track ingestion job status
- Why document pipelines matter for GenAI systems

## Concepts

- `UploadFile`
- `BackgroundTasks`
- In-memory job status tracking
- File decoding
- Basic ingestion workflow design

## Why This Matters In GenAI

Many AI apps ingest files before they can answer questions. Uploading a document, extracting text, chunking content, and generating embeddings are often asynchronous steps. This day introduces that pattern.

## Run It

```bash
cd Day-09-Background-Tasks-Uploads
uvicorn main:app --reload
```

## Endpoints To Try

- `POST /documents/upload`
- `GET /jobs/{job_id}`

## Bonus

Add support for markdown files and store metadata such as file size and upload time.

