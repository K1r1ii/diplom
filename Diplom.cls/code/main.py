import logging

import uvicorn
from fastapi import FastAPI, HTTPException, status, Request
from src.auth.router import router as auth_router
from src.profile.router import router as profile_router
from src.inventory.router import router as inventory_router
from src.events.router import router as events_router
from src.events.router_event_team import router as event_team_router
from src.events.router_event_checklist import router as event_checklist_router
from src.core.exceptions import DatabaseError, DatabaseInternalError
from src.logger import setup_logging

logger = logging.getLogger(__name__)


app = FastAPI(
    title="Svetlya4kiAPI",
    description="API service for business management in the technical production sector.",
    contact={
        "name": "Kirill Salnikov",
        "url": "https://t.me/Klr11111",
        "email": "my@ksalnikov.ru"
    },
)

setup_logging()
logger.info("Application started")

@app.exception_handler(DatabaseInternalError)
def db_internal_handler(request: Request, exc: Exception):
    """ Internal database error handler """
    logger.error("Database internal error: %s | path: %s", exc, request.url.path)
    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Internal Error"
    )

@app.exception_handler(DatabaseError)
def db_exception_handler(request: Request, exc: Exception):
    """ Database error handler """
    logger.warning("Database error: %s | path: %s", exc, request.url.path)
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=f"Invalid data: {exc}"
    )


app.include_router(auth_router, prefix="/api")
app.include_router(profile_router, prefix="/api")
app.include_router(inventory_router, prefix="/api")
app.include_router(events_router, prefix="/api")
app.include_router(event_team_router, prefix="/api")
app.include_router(event_checklist_router, prefix="/api")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
