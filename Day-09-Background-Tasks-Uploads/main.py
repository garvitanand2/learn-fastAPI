from fastapi import BackgroundTasks, FastAPI, File, HTTPException, UploadFile

from services import JOB_STORE, create_job, process_document


app = FastAPI(title="Day 09 - Background Tasks and File Uploads")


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


@app.get("/jobs/{job_id}")
async def get_job_status(job_id: str) -> dict[str, object]:
    job = JOB_STORE.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")
    return {"job_id": job_id, **job}

