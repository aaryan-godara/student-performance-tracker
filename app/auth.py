"""
JWT Authentication module
"""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from pydantic import BaseModel
import hashlib
import os

# Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production-123456789")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login", auto_error=False)


def hash_password(password: str) -> str:
    """Simple SHA256 password hashing (for demo purposes)"""
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password_simple(plain_password: str, hashed_password: str) -> bool:
    """Verify password using SHA256"""
    return hash_password(plain_password) == hashed_password


# Schemas
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None


class UserCreate(BaseModel):
    username: str
    password: str
    role: str = "user"  # admin, faculty, user


class UserLogin(BaseModel):
    username: str
    password: str


class User(BaseModel):
    id: int
    username: str
    role: str
    is_active: bool

    class Config:
        from_attributes = True


# In-memory user store (for demo - in production use database)
fake_users_db = {
    "admin": {
        "id": 1,
        "username": "admin",
        "hashed_password": hash_password("admin123"),
        "role": "admin",
        "is_active": True
    },
    "faculty": {
        "id": 2,
        "username": "faculty",
        "hashed_password": hash_password("faculty123"),
        "role": "faculty",
        "is_active": True
    }
}


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return verify_password_simple(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password"""
    return hash_password(password)


def get_user(username: str) -> Optional[dict]:
    """Get user from database"""
    if username in fake_users_db:
        return fake_users_db[username]
    return None


def authenticate_user(username: str, password: str) -> Optional[dict]:
    """Authenticate a user"""
    user = get_user(username)
    if not user:
        return None
    if not verify_password(password, user["hashed_password"]):
        return None
    return user


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def create_user(username: str, password: str, role: str = "user") -> dict:
    """Create a new user"""
    if username in fake_users_db:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    new_id = max(u["id"] for u in fake_users_db.values()) + 1
    fake_users_db[username] = {
        "id": new_id,
        "username": username,
        "hashed_password": get_password_hash(password),
        "role": role,
        "is_active": True
    }
    return fake_users_db[username]


async def get_current_user(token: str = Depends(oauth2_scheme)) -> Optional[dict]:
    """Get current user from JWT token (optional auth)"""
    if token is None:
        return None
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            return None
        token_data = TokenData(username=username)
    except JWTError:
        return None
    
    user = get_user(username=token_data.username)
    return user


async def get_current_user_required(token: str = Depends(oauth2_scheme)) -> dict:
    """Get current user from JWT token (required auth)"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    if token is None:
        raise credentials_exception
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except JWTError:
        raise credentials_exception
    
    user = get_user(username=token_data.username)
    if user is None:
        raise credentials_exception
    return user


def require_role(required_roles: list):
    """Dependency to require specific roles"""
    async def role_checker(current_user: dict = Depends(get_current_user_required)):
        if current_user["role"] not in required_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return current_user
    return role_checker
