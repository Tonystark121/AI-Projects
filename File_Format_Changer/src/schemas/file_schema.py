from pydantic import Field, BaseModel, field_validator
from config.supported_format import SUPPORTED_FORMATS
from typing import Optional
from services.job_state import JobStatus

class FileInputFormat(BaseModel):
    file_name : str = Field(description='input file name')
    source_format : str
    target_format : str

    @field_validator('source_format', 'target_format')
    @classmethod
    def validate_source_format(cls, value):

        value = value.lower().strip().lstrip(".")

        if value not in SUPPORTED_FORMATS:
            raise ValueError('Invalid file format. Please enter correct file format.')

        return value

class FileUpdateFormat(BaseModel):
    file_name: Optional[str] = None
    source_format: Optional[str] = None
    target_format: Optional[str] = None

    @field_validator("source_format", "target_format")
    @classmethod
    def validate_format(cls, value):

        if value is None:
            return value

        value = value.lower().strip().lstrip(".")

        if value not in SUPPORTED_FORMATS:
            raise ValueError("Unsupported file format")

        return value

class FileStatus(BaseModel):
    status : JobStatus
    error_message: str = Field(default=None)