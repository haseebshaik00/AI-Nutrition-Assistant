import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.exception_handlers import (
    request_validation_exception_handler
)

from app.routers.calorie import router as calorie_router
from app.routers.nutrition import router as nutrition_router
from app.routers.diet import router as diet_router


app = FastAPI(title="NourishAI NutriLab API", version="1.1.1")

app.include_router(calorie_router)
app.include_router(nutrition_router)
app.include_router(diet_router)


# Global logging mechanism
logger = logging.getLogger("uvicorn.error")


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):

    for error in exc.errors():

        logger.error(
            f"Validation Error | "
            f"Endpoint: {request.url.path} | "
            f"Field: {error['loc']} | "
            f"Message: {error['msg']}"
        )

    return await request_validation_exception_handler(
        request, exc
    )


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/api/health")
def health_check():

    return {
        "status": "healthy",
        "message": "NutriLab server is running"
    }
