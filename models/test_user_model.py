import pytest
from models.user_model import RegisteredUser
from roles_constants.roles import Roles


class TestUserModel:

    def test_valid_user_model(self, registration_user_data):
        """Тест создания модели RegisteredUser из данных TestUser."""
        user_data = registration_user_data.model_dump()
        user = RegisteredUser(**user_data)

        assert user.email == registration_user_data.email
        assert user.fullName == registration_user_data.fullName
        assert user.password == registration_user_data.password
        assert user.passwordRepeat == registration_user_data.passwordRepeat
        assert user.roles == [Roles.USER.value]

        print(f"✓ Модель успешно создана для {user.email}")

    def test_invalid_email(self):
        """Негативный тест: невалидный email"""
        invalid_data = {
            "email": "not-an-email",
            "fullName": "Test User",
            "password": "password123",
            "passwordRepeat": "password123",
            "roles": [Roles.USER.value]
        }

        with pytest.raises(ValueError) as exc_info:
            RegisteredUser(**invalid_data)

        print(f"✓ Невалидный email вызвал ошибку: {exc_info.value}")

    def test_short_password(self):
        """Негативный тест: слишком короткий пароль"""
        invalid_data = {
            "email": "test@example.com",
            "fullName": "Test User",
            "password": "short",
            "passwordRepeat": "short",
            "roles": [Roles.USER.value]
        }

        with pytest.raises(ValueError) as exc_info:
            RegisteredUser(**invalid_data)

        print(f"✓ Короткий пароль вызвал ошибку: {exc_info.value}")

    def test_optional_fields(self, registration_user_data):
        """Тест: опциональные поля могут отсутствовать"""
        user_data = registration_user_data.model_dump()
        user = RegisteredUser(**user_data)

        assert user.verified is None
        assert user.banned is None
        print("✓ Опциональные поля установлены в None")

    def test_optional_fields_with_values(self):
        """Тест: опциональные поля могут быть заданы"""
        data = {
            "email": "test@example.com",
            "fullName": "Test User",
            "password": "password123",
            "passwordRepeat": "password123",
            "roles": [Roles.USER.value],
            "verified": True,
            "banned": False
        }

        user = RegisteredUser(**data)

        assert user.verified is True
        assert user.banned is False
        print(f"✓ Опциональные поля успешно установлены: verified={user.verified}, banned={user.banned}")