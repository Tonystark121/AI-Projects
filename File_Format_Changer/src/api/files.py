from fastapi import APIRouter

router = APIRouter()

@router.get("/")
def get_saved_files():
    return {"message": "All files retrieved"}