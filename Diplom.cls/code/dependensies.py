import logging
from typing import Dict

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.auth.auth_dao import UserDAO
from src.auth.constants import TOKEN_TYPE_FIELD, ACCESS_TOKEN_TYPE, REFRESH_TOKEN_TYPE
from src.auth.models import User
from src.auth.security.jwt import Jwt

logger = logging.getLogger(__name__)

security = HTTPBearer()


def get_token_payload(token_type: str, identity) -> Dict:
    """ Getting token data + checking token type """
    token = identity.credentials
    data = Jwt.decode_jwt_token(token)
    type_from_token = data.get(TOKEN_TYPE_FIELD)
    if type_from_token is None or type_from_token != token_type:
        logger.warning("Invalid token type: expected %s, got %s", token_type, type_from_token)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type"
        )
    return data


def get_user_by_token(token_data: dict) -> User:
    """ Getting user by token data """
    user_id = token_data.get("id")
    if not user_id:
        logger.warning("Token missing user id")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token missing user id"
        )
    data = UserDAO.get_by_id(user_id)
    if data is None:
        logger.warning("User from token not found: id=%s", user_id)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User from token not found"
        )
    user: User = User(**data)
    logger.debug("Authenticated user: %s (%s)", user.email, user.id)
    return user


def get_auth_user(token_type: str):
    async def get_user_from_token_type(
            credentials: HTTPAuthorizationCredentials = Depends(security)
    ) -> User:
        payload = get_token_payload(token_type, credentials)
        user = get_user_by_token(payload)
        return user
    return get_user_from_token_type


get_current_user_by_access_token = get_auth_user(ACCESS_TOKEN_TYPE)
get_current_user_by_refresh_token = get_auth_user(REFRESH_TOKEN_TYPE)
