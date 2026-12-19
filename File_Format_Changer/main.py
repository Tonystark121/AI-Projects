from fastapi import FastAPI
from api import user, files, jobs
app = FastAPI(title="File Format Changer")


app.include_router( user.router, prefix="/users",  tags=["Users"])

app.include_router( files.router, prefix="/files",  tags=["Files"])

app.include_router( jobs.router, prefix="/api/v1/jobs",  tags=["Jobs"])

@app.get("/")
def home_page():
    return {
        "message": "welcome to home page of File Format Changer",
        "status": "OK",
        "statusCode": 200
    }


@app.get("/health")
def health_page():
    return {
        "message": "welcome to home page of File Format Changer",
        "status": 'healthy',
        "statusCode": 200
    }

@app.get("/about")
def info_page():
    return {
        "name": "File Format Changer",
        "version": "0.1.0",
        "description": "An API for managing file conversions"
    }