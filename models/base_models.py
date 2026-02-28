from pydantic import BaseModel, Field, field_validator, field_serializer
from typing import Optional, List
import datetime
from roles_constants.roles import Roles


class TestUser(BaseModel):
    __test__ = False
    email: str
    fullName: str
    password: str
    passwordRepeat: str = Field(..., min_length=1, max_length=20,
                                description="passwordRepeat должен полностью совпадать с полем password")
    roles: list[Roles] = [Roles.USER]
    verified: Optional[bool] = None
    banned: Optional[bool] = None

    @field_validator("passwordRepeat")
    def check_password_repeat(cls, value: str, info) -> str:
        if "password" in info.data and value != info.data["password"]:
            raise ValueError("Пароли не совпадают")
        return value

    @field_serializer('roles')
    def serialize_roles(self, roles: list[Roles]) -> list[str]:
        """Сериализует список Roles в список строк"""
        return [role.value for role in roles]

    def model_dump_for_api(self):
        """Возвращает словарь только с полями, которые нужны API для регистрации"""
        data = self.model_dump(exclude_unset=True)
        data.pop('verified', None)
        data.pop('banned', None)
        return data


class RegisterUserResponse(BaseModel):
    id: str
    email: str = Field(pattern=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$",
                       description="Email пользователя")
    fullName: str = Field(min_length=1, max_length=100,
                         description="Полное имя пользователя")
    verified: bool
    banned: Optional[bool] = Field(None, description="Забанен ли пользователь")  # ← Optional!
    roles: List[Roles]
    createdAt: str = Field(description="Дата и время создания пользователя в формате ISO 8601")

    @field_validator("createdAt")
    def validate_created_at(cls, value: str) -> str:
        try:
            datetime.datetime.fromisoformat(value)
        except ValueError:
            raise ValueError("Некорректный формат даты и времени. Ожидается формат ISO 8601.")
        return value

    @field_serializer('roles')
    def serialize_roles(self, roles: list[Roles]) -> list[str]:
        return [role.value for role in roles]

class RegistrationUser(BaseModel):
    """Модель для данных регистрируемого пользователя"""
    email: str
    fullName: str
    password: str
    passwordRepeat: str
    roles: List[str]