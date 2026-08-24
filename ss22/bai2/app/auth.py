import os
import bcrypt

from datetime import datetime,timedelta

from dotenv import load_dotenv
from jose import jwt
from jose import JWTError


load_dotenv()

MEDCARE_SECRET_KEY = os.getenv(
    "MEDCARE_SECRET_KEY"
)

ALGORITHM = os.getenv(
    "ALGORITHM",
    "HS256"
)

ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv(
        "ACCESS_TOKEN_EXPIRE_MINUTES",
        "20"
    )
)


def hash_password(password: str) -> str:
    hashed_password = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    )

    return hashed_password.decode("utf-8")


def verify_password(
    password: str,
    hashed_password: str
) -> bool:
    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed_password.encode("utf-8")
    )


def create_access_token(
    username: str,
    role: str
) -> str:

    now = datetime.utcnow()

    payload = {
        "sub": username,
        "role": role,
        "iat": now,
        "exp": now + timedelta(
            minutes=20
        )
    }

    token = jwt.encode(
        payload,
        MEDCARE_SECRET_KEY,
        algorithm="HS256"
    )

    return token


def decode_access_token(token: str):
    try:
        payload = jwt.decode(
            token,
            MEDCARE_SECRET_KEY,
            algorithms=["HS256"]
        )

        return payload

    except JWTError:
        return None