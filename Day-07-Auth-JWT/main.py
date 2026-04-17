from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from security import (
    Token,
    UserCreate,
    UserPublic,
    UserRecord,
    authenticate_user,
    create_access_token,
    get_current_user,
    hash_password,
    users_db,
)


app = FastAPI(title="Day 07 - JWT Authentication")


@app.post("/auth/register", response_model=UserPublic, status_code=201)
async def register(payload: UserCreate) -> UserPublic:
    if payload.username in users_db:
        raise HTTPException(status_code=400, detail="Username already exists.")

    users_db[payload.username] = UserRecord(
        username=payload.username,
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
    )
    return UserPublic(username=payload.username, full_name=payload.full_name)


@app.post("/auth/token", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()) -> Token:
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Token(access_token=create_access_token(subject=user.username))


@app.get("/me", response_model=UserPublic)
async def read_me(current_user: UserPublic = Depends(get_current_user)) -> UserPublic:
    return current_user


@app.post("/secure/generate")
async def secure_generate(current_user: UserPublic = Depends(get_current_user)) -> dict[str, str]:
    return {
        "message": f"Protected AI route accessed by {current_user.username}.",
        "note": "In production this would call an LLM or embeddings service.",
    }

