from enum import StrEnum

class JobStatus(StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

CONVERSION_MAP = {
    "pdf": {"txt"},
    "docx": {"pdf", "txt"},
    "jpg": {"png", "webp"},
    "png": {"jpg", "webp"},
    "txt": {"pdf"},
    "webp": {"jpg", "png"}
}

ALLOWED_TRANSITIONS = {
    JobStatus.PENDING: {JobStatus.PROCESSING, JobStatus.CANCELLED},
    JobStatus.PROCESSING: {JobStatus.COMPLETED, JobStatus.FAILED},
    JobStatus.COMPLETED: set(),
    JobStatus.FAILED: set(),
    JobStatus.CANCELLED: set()
}

def validate_transition(current_state, new_state):

    if new_state not in ALLOWED_TRANSITIONS.get(current_state):
        return False

    return True

def check_conversion_allowed(source_format, target_foramt):
    if target_foramt not in CONVERSION_MAP.get(source_format):
        return False

    return True