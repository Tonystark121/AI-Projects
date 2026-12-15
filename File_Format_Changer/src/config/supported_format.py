SUPPORTED_FORMATS = {
    "pdf", "doc", "docx", "odt", "rtf", "txt",
    "md", "html", "epub",
    "xls", "xlsx", "xlsm", "csv", "tsv", "ods",
    "ppt", "pptx", "odp",
    "jpg", "jpeg", "png", "webp", "gif",
    "bmp", "tiff", "svg", "ico", "heic",
    "mp3", "wav", "aac", "m4a", "flac", "ogg",
    "mp4", "mkv", "mov", "avi", "webm",
    "zip", "rar", "7z", "tar", "gz"
}


# Temporary storage of jobs, will connect to db in later stages
JOBS_DETAILS = [
    {
        "job_id": "550e8400e29b41d4a716446655440000",
        "filename": "annual_report.pdf",
        "source_format": "pdf",
        "target_format": "docx",
        "status": "pending"
    }
]

# RoadMap :
    # 1. Upload file Computer, drag & drop, cloud storage 2. File detection Detect extension, MIME type and actual file contents 3.  Target format selection Validate conversion compatibility 4. Conversion service Perform the actual conversion 5. Download converted file Return the converted file to the user