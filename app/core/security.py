from datetime import datetime, timezone, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from dotenv import load_dotenv
import os
from app.core.exceptions import PasswordTooShortException

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def validate_password(password: str):
    """
    Validates the given password to ensure it meets the minimum length requirement.
    Raises PasswordTooShortException if the password is less than 8 characters.
    """
    if len(password) < 8:
        raise PasswordTooShortException()


def hash_password(password: str):
    """
    Hashes the given password using bcrypt after validating it.
    Raises HTTPException if the password validation fails.
    """
    try:
        validate_password(password)
    except PasswordTooShortException as e:
        raise HTTPException(status_code=400, detail=str(e))
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str):
    """
    Verifies that the plain password matches the hashed password using bcrypt.
    Returns True if the passwords match, otherwise False.
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict):
    """
    Creates a JWT access token with the given data and expiration time.
    The token includes an expiration claim based on ACCESS_TOKEN_EXPIRE_MINUTES.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    """
    Retrieves the current user from the database using the provided JWT token.
    Decodes the token, validates the credentials, and fetches the user by email.
    Raises HTTPException if the token is invalid or the user does not exist.
    """
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials"
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception

    return user

def get_current_admin(current_user: User = Depends(get_current_user)):
    """
    Ensures the current user has admin privileges.
    Raises HTTPException if the user's role is not "admin".
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )
    return current_user
