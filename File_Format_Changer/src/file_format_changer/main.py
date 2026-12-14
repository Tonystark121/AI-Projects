from fastapi import FastAPI
from pydantic import Field

app = FastAPI(title="File Format Changer")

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

@app.get("/api/v1/info")
def info_page():
    return {
        "message": "welcome to Information Page of File Format Changer, this describes what this app does",
        "status": 'OK',
        "statusCode": 200
    }