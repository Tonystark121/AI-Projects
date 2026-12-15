from pydantic import Field, BaseModel, field_validator
from config.supported_format import SUPPORTED_FORMATS

class FileInputFormat(BaseModel):
    file_name : str = Field(description='input file name')
    source_format : str = Field(description='input file format')
    target_format : str = Field(description='target file format')

    @classmethod
    @field_validator('source_format', 'target_format')
    def validate_source_format(cls, value):

        value = value.lower().strip().lstrip(".")

        if value not in SUPPORTED_FORMATS:
            raise ValueError('Invalid file format. Please enter correct file format.')

        return value

