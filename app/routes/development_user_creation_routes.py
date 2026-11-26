# app/routes/development_user_creation_routes.py
from app.routes.routes_imports import *
from app.models.organisation import Organisation
from app.models.user import User as UserModel

router = APIRouter(prefix="/users", tags=["users"])


# -------------------------
# USER CREATION
# -------------------------

@router.post("/", response_model=UserResponse, status_code=CREATED)
def create_user_route(user: UserCreate, db: Session = Depends(get_db)):

    existing = db.query(UserModel).filter(
        or_(UserModel.email == user.email, UserModel.username == user.username)
    ).first()

    if existing:
        raise HTTPException(status_code=BAD_REQUEST, detail="Email or username already in use.")

    personal_org = Organisation(
        organisation_name=user.username,
        max_users=100,
        grace_percent=0,
    )

    db.add(personal_org)
    db.commit()
    db.refresh(personal_org)

    return create_user(db, user, personal_org.organisation_id)

