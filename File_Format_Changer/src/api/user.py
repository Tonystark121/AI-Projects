# here we will define routes 
from fastapi import APIRouter

router = APIRouter()

@router.get("/")
def get_all_users():
    return {"message": "Get all users"}
