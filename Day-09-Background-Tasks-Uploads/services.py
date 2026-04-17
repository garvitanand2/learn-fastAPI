import time
from uuid import uuid4


JOB_STORE: dict[str, dict[str, object]] = {}


def create_job(filename: str) -> str:
    job_id = str(uuid4())
    JOB_STORE[job_id] = {"status": "queued", "filename": filename, "summary": None}
    return job_id


def process_document(job_id: str, text: str) -> None:
    # A background task keeps the upload endpoint responsive even if ingestion is slow.
    JOB_STORE[job_id]["status"] = "processing"
    time.sleep(1)
    JOB_STORE[job_id]["status"] = "completed"
    JOB_STORE[job_id]["summary"] = f"Extracted {len(text.split())} words from uploaded document."

