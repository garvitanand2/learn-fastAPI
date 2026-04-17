# Day 07: Authentication With JWT

## What You Will Learn

- How token-based authentication works
- How to issue and validate JWT access tokens
- How to protect FastAPI routes with Bearer tokens
- Why auth matters for AI systems with usage limits and private data

## Concepts

- OAuth2 password flow basics
- JWT structure and encoding/decoding
- Password hashing (SHA256 for learning; use bcrypt in production)
- Protected routes with `Depends(get_current_user)`
- Bearer token validation

## Why This Matters In GenAI

AI endpoints can be expensive and sensitive. Authentication helps you restrict access, attribute usage, protect private documents, and prepare for billing or quota features.

## Code Walkthrough

### `security.py` — Auth Module

```python
SECRET_KEY = "replace-this-in-real-projects"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")
```

`SECRET_KEY` is used to sign JWT tokens. `oauth2_scheme` tells FastAPI where to find the token (in the `Authorization: Bearer <token>` header) and where to redirect for token creation.

```python
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password: str, hashed_password: str) -> bool:
    return hash_password(password) == hashed_password
```

Simple password hashing. In production, use `bcrypt` or `argon2`.

```python
def create_access_token(subject: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": subject, "exp": expire}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
```

Creates a JWT token with the username as `sub` (subject) and an expiration time. The token is signed with `SECRET_KEY`.

```python
async def get_current_user(token: str = Depends(oauth2_scheme)) -> UserPublic:
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if not username:
            raise credentials_error
    except JWTError as exc:
        raise credentials_error from exc

    user = users_db.get(username)
    if not user:
        raise credentials_error
    return UserPublic(username=user.username, full_name=user.full_name)
```

Dependency that verifies the JWT token and returns the authenticated user. If the token is missing, invalid, or expired, it raises 401.

### `main.py` — Protected Routes

```python
users_db: dict[str, UserRecord] = {
    "demo": UserRecord(
        username="demo",
        full_name="Demo User",
        hashed_password=hashlib.sha256("fastapi123".encode()).hexdigest(),
    )
}
```

Pre-populated user database with one demo account. Password is `fastapi123`.

---

## API Endpoints

### `POST /auth/register`

**What it does:** Creates a new user account. Returns 400 if the username already exists.

**Request body:**
```json
{
  "username": "alice",
  "password": "securepassword123",
  "full_name": "Alice Smith"
}
```

**Response (201):**
```json
{
  "username": "alice",
  "full_name": "Alice Smith"
}
```

---

### `POST /auth/token`

**What it does:** Logs in a user and issues a JWT access token. Uses the OAuth2 password flow (form-encoded credentials).

**Request body (form-encoded):**
```
username=demo&password=fastapi123
```

Or via cURL:
```bash
curl -X POST http://localhost:8000/auth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=demo&password=fastapi123"
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJkZW1vIiwiZXhwIjoxNjk2ODEyMzQ1fQ.7RkzTHv...",
  "token_type": "bearer"
}
```

---

### `GET /me`

**What it does:** Returns the currently authenticated user. Requires the `Authorization: Bearer <token>` header.

**Headers:**
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200):**
```json
{
  "username": "demo",
  "full_name": "Demo User"
}
```

**Response (401):** If token is missing or invalid

```json
{ "detail": "Could not validate credentials." }
```

---

### `POST /secure/generate`

**What it does:** A protected endpoint that only authenticated users can access. Returns a message acknowledging the authenticated user.

**Headers:**
```
Authorization: Bearer <valid_token>
```

**Response (200):**
```json
{
  "message": "Protected AI route accessed by demo.",
  "note": "In production this would call an LLM or embeddings service."
}
```

**Response (401):** If not authenticated

---

## Run It

```bash
cd Day-07-Auth-JWT
uvicorn main:app --reload
```

## Testing Flow

1. **Register a user:**
   ```bash
   curl -X POST http://localhost:8000/auth/register \
     -H "Content-Type: application/json" \
     -d '{"username":"bob","password":"pass123","full_name":"Bob Jones"}'
   ```

2. **Get a token:**
   ```bash
   curl -X POST http://localhost:8000/auth/token \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "username=bob&password=pass123"
   ```

3. **Call a protected endpoint:**
   ```bash
   curl -H "Authorization: Bearer <token>" http://localhost:8000/me
   ```

## Bonus

Add a `role` field (e.g., `admin`, `developer`, `viewer`) to the user model. Then restrict `/secure/generate` to only `admin` and `developer` roles.
