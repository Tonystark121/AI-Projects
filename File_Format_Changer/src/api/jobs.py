from fastapi import APIRouter, status, HTTPException
from schemas.file_schema import FileInputFormat
from config.supported_format import JOBS_DETAILS
import uuid

router = APIRouter()


# Get all jobs
@router.get("/", status_code=status.HTTP_200_OK)
def get_saved_jobs():

    return {
        "message": "All jobs fetched successfully.",
        "jobs": JOBS_DETAILS
    }


# Create a job
@router.post("/", status_code=status.HTTP_201_CREATED)
def create_job(input_file: FileInputFormat):

    if input_file.source_format == input_file.target_format:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Source and target formats cannot be identical."
        )

    # Generate unique job ID
    job_id = uuid.uuid4().hex

    # Create job details
    job_details = {
        "job_id": job_id,
        "filename": input_file.file_name,
        "source_format": input_file.source_format,
        "target_format": input_file.target_format,
        "status": "pending"
    }

    # Save job
    JOBS_DETAILS.append(job_details)

    return job_details


# Get a specific job
@router.get("/{job_id}", status_code=status.HTTP_200_OK)
def get_job_by_id(job_id: str):

    for job in JOBS_DETAILS:
        if job["job_id"] == job_id.strip():
            return job

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Invalid job ID"
    )

@router.patch("/{job_id}", status_code=status.HTTP_200_OK)
def update_job_by_id(job_id: str, input_file: FileInputFormat):

    job = next( (job for job in JOBS_DETAILS if job["job_id"] == job_id.strip()), None )

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invalid job ID"
        )
    # Get only the fields provided by the user
    update_fields = input_file.model_dump(exclude_unset=True)

    if not update_fields:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update"
        )

    # Update job details
    job.update(update_fields)

    return {
        "message": "Job updated successfully",
        "job": job
    }

@router.delete("/{job_id}", status_code=status.HTTP_200_OK)
def delete_job_by_id(job_id: str):

    for job in JOBS_DETAILS:
        if job["job_id"] == job_id.strip():
            JOBS_DETAILS.remove(job)
            return {
                "message": "Deleted job successfully.",
                "jobs": JOBS_DETAILS
            }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Invalid job ID"
    )