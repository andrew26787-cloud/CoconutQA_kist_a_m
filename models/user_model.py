from pydantic import BaseModel, EmailStr, Field
from roles_constants.roles import Roles
from typing import List, Optional


class RegisteredUser(BaseModel):
    """
    Pydantic модель для данных зарегистрированного пользователя.
    """
    email: EmailStr = Field(..., description="Email пользователя")
    fullName: str = Field(..., min_length=2, max_length=100, description="Полное имя")
    password: str = Field(..., min_length=8, description="Пароль")
    passwordRepeat: str = Field(..., description="Подтверждение пароля")
    roles: List[str] = Field(default=[Roles.USER.value], description="Роли пользователя")
    verified: Optional[bool] = Field(None, description="Подтвержден ли email")
    banned: Optional[bool] = Field(None, description="Забанен ли пользователь")