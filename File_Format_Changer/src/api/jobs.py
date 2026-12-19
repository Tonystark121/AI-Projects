from fastapi import APIRouter, status, Query
from schemas.file_schema import FileInputFormat, FileUpdateFormat, FileStatus
from services.job_services import JobRepository

router = APIRouter()

# Get all jobs -> filter, sort, count, paginate
@router.get("/", status_code=status.HTTP_200_OK)
def get_saved_jobs( status: str = None, source_format: str = None, search: str = None,
    limit: int = Query(default=10, ge=1, le=100), offset: int = Query(default=0, ge=0), sort: str = "created_at_desc"
):
    return JobRepository.get_saved_job(status=status, source_format=source_format, search=search, limit=limit, offset=offset, sort=sort)

# Create a job
@router.post("/", status_code=status.HTTP_201_CREATED)
def create_job(input_file: FileInputFormat):
    return JobRepository.create_job_handler(input_file=input_file)


# Get a specific job
@router.get("/{job_id}", status_code=status.HTTP_200_OK)
def get_job_by_id(job_id: str):
    return JobRepository.get_job_handler(job_id=job_id)

@router.patch("/{job_id}/status")
def update_job_status(job_id: str, file_status: FileStatus):
    return JobRepository.update_job_status_handler(job_id=job_id,file_status=file_status)

@router.patch("/{job_id}", status_code=status.HTTP_200_OK)
def update_job_by_id(job_id: str, input_file: FileUpdateFormat):
    return JobRepository.update_job_handler(job_id=job_id, input_file = FileUpdateFormat)

@router.delete("/{job_id}", status_code=status.HTTP_200_OK)
def delete_job_by_id(job_id: str):
    return JobRepository.delete_job_handler(job_id=job_id)

@router.get('/{source_format}')
def get_format(source_format = str):
    return JobRepository.get_format_handler(source_format = source_format)