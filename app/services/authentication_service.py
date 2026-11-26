# app/services/authentication_service.py

from app.services.services_imports import *
from app.services.user_service import get_user_by_username
import secrets
import logging
import uuid

# Algorithm + token expiry settings
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

MAX_TOKENS_FOR_SECRET_KEY = 1_000_000

# In-memory state (replace with DB/Redis if persistence needed)
SECRET_KEY = secrets.token_urlsafe(64)
_token_count = 0
_key_history = []

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token", auto_error=False)


def _generate_new_secret_key() -> str:
    return secrets.token_urlsafe(64)


def _get_current_secret_key() -> str:
    global SECRET_KEY, _token_count
    if SECRET_KEY is None:
        SECRET_KEY = _generate_new_secret_key()
        _token_count = 0
    return SECRET_KEY


def _register_token_generation() -> str:
    global SECRET_KEY, _token_count, _key_history

    if SECRET_KEY is None:
        SECRET_KEY = _generate_new_secret_key()
        _token_count = 0

    _token_count += 1

    if _token_count >= MAX_TOKENS_FOR_SECRET_KEY:
        _key_history.append({"key": SECRET_KEY, "rotated_at": datetime.utcnow()})
        SECRET_KEY = _generate_new_secret_key()
        _token_count = 0

    return SECRET_KEY


def verify_password(plain_password: str, hashed_password: str) -> bool:
    password_bytes = plain_password.encode("utf-8")
    hash_bytes = hashed_password.encode("utf-8")
    return bcrypt.checkpw(password_bytes, hash_bytes)


def get_password_hash(plain_password: str) -> str:
    password_bytes = plain_password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed_bytes = bcrypt.hashpw(password_bytes, salt)
    return hashed_bytes.decode("utf-8")


def validate_password(password: str):
    if len(password) < 12:
        raise HTTPException(BAD_REQUEST, "Password must be at least 12 characters")

    if len(password) > 128:
        raise HTTPException(BAD_REQUEST, "Password too long")

    classes = 0
    classes += bool(re.search(r"[a-z]", password))
    classes += bool(re.search(r"[A-Z]", password))
    classes += bool(re.search(r"[0-9]", password))
    classes += bool(re.search(r"[^a-zA-Z0-9]", password))

    if classes < 4:
        raise HTTPException(
            BAD_REQUEST,
            "Password must include at least four of: lowercase, uppercase, numbers, symbols",
        )


def authenticate(db: Session, username: str, password: str):
    user = get_user_by_username(db, username, "SYSTEM", "SYSTEM", "SYSTEM")

    if not user or not verify_password(password, user.password):
        raise HTTPException(status_code=UNAUTHORIZED, detail="Invalid credentials")

    if not user.active:
        raise HTTPException(status_code=BAD_REQUEST, detail="Deactivated user")

    return user


def create_token(user_data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = user_data.copy()

    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})

    secret_key = _register_token_generation()

    return jwt.encode(to_encode, secret_key, algorithm=ALGORITHM)


def get_token_cookie(access_token: str | None = Cookie(None)) -> str | None:
    return access_token


def get_token(
    header_token: str = Depends(oauth2_scheme),
    cookie_token: str = Depends(get_token_cookie),
) -> str:
    if header_token:
        return header_token
    if cookie_token:
        return cookie_token
    raise HTTPException(status_code=UNAUTHORIZED, detail="Token missing")

def validate_token(
    response: Response,
    token: str,
):
    try:
        payload = jwt.decode(
            token,
            _get_current_secret_key(),
            algorithms=[ALGORITHM],
        )
    except ExpiredSignatureError:
        response.delete_cookie("access_token", path="/")
        raise HTTPException(status_code=UNAUTHORIZED, detail="Token expired")
    except InvalidTokenError:
        response.delete_cookie("access_token", path="/")
        raise HTTPException(status_code=UNAUTHORIZED, detail="Invalid token")

    subject_id = payload.get("sub")

    if not subject_id:
        raise HTTPException(status_code=UNAUTHORIZED, detail="Invalid token payload")


    return payload


def login(db: Session, username: str, password: str) -> str:
    user = authenticate(db, username, password)

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    access_token = create_token(
        user_data={"sub": str(user.user_id), "role": user.role},
        expires_delta=access_token_expires,
    )

    return access_token