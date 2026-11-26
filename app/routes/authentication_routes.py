#app/routes/authentication_routes.py
from app.routes.routes_imports import *

from app.utils.limiter import limiter 
router = APIRouter(prefix="/auth",tags=["authentication"])

@router.get("/me/", response_model=UserResponse)
@limiter.limit("10/minute")
def get_current_user_route(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    token=Depends(get_token),
):
    validate_token(response, token)

    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=UNAUTHORIZED,
            detail="Invalid token payload",
        )

    current_user = get_user_by_id(
        db, 
        UUID(user_id), 
        "/auth/me/", 
        "GET", 
        "ACCESSED_OWN_USER_DETAIL"
    )

    if current_user.active is False:
        raise HTTPException(
            status_code=BAD_REQUEST,
            detail="Deactivated user",
        )

    return current_user


@router.post("/token",response_model = Token)
@limiter.limit("10/minute")
def post_access_token(request: Request, response : Response,form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    access_token = login(db,form_data.username,form_data.password)
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=False,
        samesite="lax",
        path="/",
        expires=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )
    return Token(access_token=access_token, token_type="bearer")

@router.post("/authenticate",response_model = UserSchema)
@limiter.limit("10/minute")
def authenticate_route(request: Request, form_data:OAuth2PasswordRequestForm = Depends(), db: Session =Depends(get_db)):
    return authenticate(db,form_data.username,form_data.password) 

@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(
        key="access_token",
        path="/",
        samesite="lax",
        secure=False
    )

    response.delete_cookie(
        key="admin_access_token",
        path="/",
        samesite="lax",
        secure=False
    )

    return {"message": "Logged out"}
