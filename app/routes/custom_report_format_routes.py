# app/routes/custom_report_format_routes.py
from app.routes.routes_imports import *
from app.services.admin_service import get_current_user_from_token

router = APIRouter(prefix="/customreportformats", tags=["customreportformats"])

@router.post("/", response_model=CustomReportFormatResponse, status_code=CREATED)
def create_custom_report_format_route(response: Response, format: CustomReportFormatCreate, db: Session = Depends(get_db), token = Depends(get_token)):
    validate_token(response, token)
    return create_custom_report_format(
        db, 
        format, 
        endpoint="/customreportformats/", 
        action="POST", 
        detail="CREATED_CUSTOM_REPORT_FORMAT"
    )


@router.get("/{custom_format_id}", response_model=CustomReportFormatResponse)
def get_custom_report_format_route(response: Response, custom_format_id: UUID, db: Session = Depends(get_db), token = Depends(get_token)):
    validate_token(response, token)
    
    user = get_current_user_from_token(response, token, db)
    
    return get_custom_report_format_by_id(
        db, 
        custom_format_id, 
        endpoint=f"/customreportformats/{custom_format_id}", 
        action="GET", 
        detail="ACCESSED_CUSTOM_REPORT_FORMAT", 
        user=user
    )