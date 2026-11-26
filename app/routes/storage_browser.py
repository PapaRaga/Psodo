# app/routes/storage_browser.py

from app.services.storage_browser_service import get_storage_browser_credentials 
from app.routes.routes_imports import *

router = APIRouter(prefix="/s3/storage-browser", tags=["Storage Browser"])

@router.post("/credentials")
async def storage_browser_credentials(request: CredentialRequest, response: Response, token: str = Depends(get_token), db: Session = Depends(get_db)):
    current_user = get_current_user_from_token(response, token, db)

    credentials = get_storage_browser_credentials(
        user_id=str(current_user.user_id),
        organisation_id=str(current_user.organisation_id),
    )

    return credentials

@router.get("/locations")
async def storage_browser_locations(response: Response, token: str = Depends(get_token), db: Session = Depends(get_db)):
    current_user = get_current_user_from_token(response, token, db)

    return {
        "items": [
            {
                "bucket": "psodo-bucket-files",   
                "id": str(current_user.user_id),
                "permissions": [
                    "list",
                    "get",
                    "write",
                    "delete",
                ],
                "prefix": f"org_{current_user.organisation_id}/user_{current_user.user_id}/",
                "type": "PREFIX",
            }
        ],
        "nextToken": None,
    }

@router.get("/files")
def list_storage_files_route(
    response: Response,
    db: Session = Depends(get_db),
    token=Depends(get_token),
):
    validate_token(response, token)

    user = get_current_user_from_token(response, token, db)

    return list_storage_files(
        db=db,
        organisation_id=str(user.organisation_id),
        user_id=str(user.user_id),
    )
