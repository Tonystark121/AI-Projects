from schemas.file_schema import FileInputFormat, FileStatus, FileUpdateFormat
from fastapi import HTTPException, status
import uuid
from datetime import datetime, timezone
from services.job_state import JobStatus, validate_transition, check_conversion_allowed, CONVERSION_MAP
from config.supported_format import JOBS_DETAILS, SUPPORTED_FORMATS
from threading import Lock
from copy import deepcopy

class JobRepository:

    lock = Lock()

    @staticmethod
    def get_saved_job(
        status: str = None, source_format: str = None, search: str = None, limit: int = 10, offset: int = 0, sort: str = "created_at_desc"
    ):
        if limit < 1 or limit > 100:
            raise HTTPException(
                status_code=400,
                detail="Limit must be between 1 and 100"
            )

        if offset < 0:
            raise HTTPException(
                status_code=400,
                detail="Offset cannot be negative"
            )

        allowed_sorts = [
            "created_at_desc",
            "created_at_asc"
        ]

        if sort not in allowed_sorts:
            raise HTTPException(
                status_code=400,
                detail="Unsupported sorting option"
            )

        jobs = JOBS_DETAILS.copy()

        # 1. Filter by status
        if status:
            jobs = [
                job for job in jobs
                if job["status"] == status.lower()
            ]

        # 2. Filter by source format
        if source_format:
            jobs = [
                job for job in jobs
                if job["source_format"] == source_format.lower()
            ]

        # 3. Search filename
        if search:
            jobs = [
                job for job in jobs
                if search.lower() in job["file_name"].lower()
            ]

        # 4. Sort
        jobs.sort(
            key=lambda job: job["created_at"],
            reverse=(sort == "created_at_desc")
        )

        # 5. Count before pagination
        total = len(jobs)

        # 6. Pagination
        paginated_jobs = jobs[offset:offset + limit]

        return {
            "items": paginated_jobs,
            "total": total,
            "limit": limit,
            "offset": offset
        }

    @staticmethod
    def create_job_handler(input_file: FileInputFormat):

        if input_file.source_format == input_file.target_format:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Source and target formats cannot be identical."
            )
        
        if not check_conversion_allowed(source_format=input_file.source_format, target_foramt=input_file.target_format):
            raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Conversion not allowed"
                )
        
        # Generate unique job ID
        job_id = uuid.uuid4().hex

        # Create job details
        job_details = {
            "job_id": job_id,
            "file_name": input_file.file_name,
            "source_format": input_file.source_format,
            "target_format": input_file.target_format,
            "status": JobStatus.PENDING,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "error_message": None
        }

        # Save job
        JOBS_DETAILS.append(job_details)
        return {
            "message": "Job created successfully",
            "job" : deepcopy(job_details)
        }

    @staticmethod
    def update_job_status_handler(job_id = str, file_status = FileStatus):
        
        with JobRepository.lock:
            
            job = next(
                    (job for job in JOBS_DETAILS if job["job_id"] == job_id.strip()),
                    None
                )
          
            if job is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Invalid job ID"
                )
            
            current_status = job["status"]
            new_status = file_status.status.value
            
                # don't allow conversion when status is not pending
            if current_status != JobStatus.PENDING :
                raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="status conversion allowed only when "
                    )
            
                # Validate status transition
            if not validate_transition(
                current_state=current_status,
                new_state=new_status
            ):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Status transition not allowed"
                )
            
                # Update job details
            job["status"] = new_status
            job["updated_at"] = datetime.now(timezone.utc).isoformat()
            
            return {
                "message": "Status updated successfully",
                "job": job
            }

    @staticmethod
    def update_job_handler(job_id: str, input_file: FileUpdateFormat):

        with JobRepository.lock:

            job = next( (job for job in JOBS_DETAILS if job["job_id"] == job_id.strip()), None )

            if job is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Invalid job ID"
                )

            if input_file.target_format == job["source_format"] or input_file.source_format == job["target_format"]:
                raise HTTPException(
                            status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Source foramt and target format can't be same"
                        )

            # update the matched job value only if value is not None
            new_details = input_file.model_dump()
            for detail, value in new_details.items():
                if value is not None:
                    job[detail] = value

            job["updated_at"] = datetime.now(timezone.utc).isoformat()

            return {
                "message": "Job updated successfully",
                "job": job
            }

    @staticmethod
    def delete_job_handler(job_id: str):

        with JobRepository.lock:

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

    @staticmethod
    def get_job_handler(job_id: str):
        for job in JOBS_DETAILS:
            if job["job_id"] == job_id.strip():
                return job

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invalid job ID"
        )

    @staticmethod
    def get_format_handler(source_format = str):
        if source_format not in SUPPORTED_FORMATS:
            raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="invalid source format"
                )
        return CONVERSION_MAP[source_format]
    