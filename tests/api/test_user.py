import pytest
from models.base_models import RegisterUserResponse
from roles_constants.roles import Roles


class TestUser:

    def test_create_user(self, super_admin, creation_user_data):
        """Тест создания пользователя с валидацией ответа через модель"""
        response = super_admin.api.user_api.create_user(creation_user_data)
        assert response.status_code == 201

        # Валидируем ответ через модель
        user_response = RegisterUserResponse(**response.json())

        assert user_response.id, "ID должен быть не пустым"
        assert user_response.email == creation_user_data['email']
        assert user_response.fullName == creation_user_data['fullName']
        assert Roles.USER.value in [role.value for role in user_response.roles]
        assert user_response.verified is True

        if user_response.banned is not None:
            assert user_response.banned is False
        else:
            print("⚠ Поле banned отсутствует в ответе API (это нормально)")

        print(f"✓ Пользователь {user_response.email} создан с ID: {user_response.id}")


    def test_get_user_by_locator(self, super_admin, creation_user_data):
        """Тест получения пользователя по ID и email"""
        # Создаем пользователя
        create_response = super_admin.api.user_api.create_user(creation_user_data)
        assert create_response.status_code == 201
        created_user = RegisterUserResponse(**create_response.json())
        user_id = created_user.id

        # Получаем по ID
        get_by_id_response = super_admin.api.user_api.get_user_info(user_id)
        assert get_by_id_response.status_code == 200
        user_by_id = RegisterUserResponse(**get_by_id_response.json())

        # Получаем по email
        get_by_email_response = super_admin.api.user_api.get_user_info(creation_user_data['email'])
        assert get_by_email_response.status_code == 200
        user_by_email = RegisterUserResponse(**get_by_email_response.json())

        # Сравниваем через model_dump
        assert user_by_id.model_dump() == user_by_email.model_dump(), \
            "Содержание ответов должно быть идентичным"

        print(f"✓ Пользователь {user_by_id.email} успешно получен по ID и email")