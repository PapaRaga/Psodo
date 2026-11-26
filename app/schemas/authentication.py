from app.schemas.schemas_imports import *

class Token(BaseModel):
    access_token: str
    token_type: str

class UserSchema(BaseModel):
    fname: str
    lname: str
    username: str
    email: str

