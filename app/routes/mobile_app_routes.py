# app/routes/mobile_app_routes.py
from app.routes.routes_imports import *

router = APIRouter(prefix="/mobile_app", tags=["mobile_app"])

@router.get("/ping")
def ping():
    return {
        "ok": True,
        "message": "pong",
        "host": socket.gethostname(),
        "time": datetime.now(timezone.utc).isoformat(),
    }