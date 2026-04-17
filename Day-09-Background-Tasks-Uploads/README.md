# Day 09: Background Tasks And File Uploads

## What You Will Learn

- How to accept uploaded files with `UploadFile`
- How to process work asynchronously after returning a response
- How to track long-running ingestion job status
- Why document pipelines matter for GenAI systems

## Concepts

- `UploadFile` for form-based file uploads
- `BackgroundTasks` for fire-and-forget work
- In-memory job status tracking
- File decoding and text extraction
- Immediate response with deferred processing

## Why This Matters In GenAI

Many AI apps ingest files before they can answer questions. Uploading a document, extracting text, chunking content, and generating embeddings are often asynchronous steps. This pattern lets you accept uploads quickly without blocking on slow processing.

## Code Walkthrough

### `services.py` — Job Management

```python
JOB_STORE: dict[str, dict[str, object]] = {}

def create_job(filename: str) -> str:
    job_id = str(uuid4())
    JOB_STORE[job_id] = {"status": "queued", "filename": filename, "summary": None}
    return job_id

def process_document(job_id: str, text: str) -> None:
    JOB_STORE[job_id]["status"] = "processing"
    time.sleep(1)  # Simulate slow work
    JOB_STORE[job_id]["status"] = "completed"
    JOB_STORE[job_id]["summary"] = f"Extracted {len(text.split())} words from uploaded document."
```

- `JOB_STORE` is an in-memory dict mapping job IDs to status and results
- `create_job()` returns a UUID and initializes the job as "queued"
- `process_document()` runs in the background — it updates status to "processing", does work, then updates to "completed"

### `main.py` — Routes

```python
@app.post("/documents/upload", status_code=202)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
) -> dict[str, str]:
    if not file.filename.endswith((".txt", ".md")):
        raise HTTPException(status_code=400, detail="Only .txt and .md files are supported in this demo.")

    raw_bytes = await file.read()
    text = raw_bytes.decode("utf-8")
    job_id = create_job(filename=file.filename)
    background_tasks.add_task(process_document, job_id, text)

    return {"job_id": job_id, "status": "accepted"}
```

- Status 202 (Accepted) tells the client "I got your request but I'm processing it asynchronously"
- `background_tasks.add_task(process_document, job_id, text)` queues work to run after the response is sent
- The client gets the `job_id` immediately so they can poll for progress

---

## API Endpoints

### `POST /documents/upload`

**What it does:** Accepts a `.txt` or `.md` file, creates a background job, and returns a job ID. The file is processed asynchronously in the background.

**Form data:**
- `file` — binary file content (`.txt` or `.md`)

**Example cURL:**
```bash
curl -X POST -F "file=@example.txt" http://localhost:8000/documents/upload
```

**Response (202):**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "accepted"
}
```

**Response (400) — for unsupported file types:**
```json
{ "detail": "Only .txt and .md files are supported in this demo." }
```

---

### `GET /jobs/{job_id}`

**What it does:** Polls the status of an ingestion job. Returns the current status and summary (if completed).

**Path parameter:** `job_id` — the UUID returned from the upload endpoint

**Response (while processing):**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "processing",
  "filename": "example.txt",
  "summary": null
}
```

**Response (after completion):**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "filename": "example.txt",
  "summary": "Extracted 250 words from uploaded document."
}
```

**Response (404) — if job not found:**
```json
{ "detail": "Job not found." }
```

---

## Run It

```bash
cd Day-09-Background-Tasks-Uploads
uvicorn main:app --reload
```

## Testing Flow

1. Upload a file:
   ```bash
   echo "This is a test file with some content." > test.txt
   curl -X POST -F "file=@test.txt" http://localhost:8000/documents/upload
   ```

2. Immediately poll the job:
   ```bash
   curl http://localhost:8000/jobs/{job_id}
   # Response shows status: "processing"
   ```

3. After a second, poll again:
   ```bash
   curl http://localhost:8000/jobs/{job_id}
   # Response shows status: "completed" with summary
   ```

## Bonus

Add support for markdown files (already works) and store metadata such as file size, upload time, and word count in the job record.
