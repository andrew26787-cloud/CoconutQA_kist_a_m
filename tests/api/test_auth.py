import pytest
import datetime
import allure
from unittest.mock import Mock
from tests.api.api_manager import ApiManager
from models.base_models import RegisterUserResponse, TestUser
from roles_constants.roles import Roles
from pytest_check import check



class TestAuthAPI:

    def test_register_user(self, api_manager: ApiManager, registration_user_data):
        """Тест регистрации пользователя с валидацией через модель"""
        response = api_manager.auth_api.register_user(user_data=registration_user_data)
        assert response.status_code == 201

        register_user_response = RegisterUserResponse(**response.json())

        assert register_user_response.email == registration_user_data.email
        assert register_user_response.fullName == registration_user_data.fullName
        assert register_user_response.verified is True

        if register_user_response.banned is not None:
            assert register_user_response.banned is False
        else:
            print("⚠ Поле banned отсутствует в ответе API (это нормально)")

        assert Roles.USER.value in [role.value for role in register_user_response.roles]

        print(f"✓ Пользователь {register_user_response.email} зарегистрирован с ID: {register_user_response.id}")

    def test_register_and_login_user(self, api_manager: ApiManager, registered_user):
        """Тест регистрации и последующего входа"""
        login_data = {
            "email": registered_user["email"],
            "password": registered_user["password"]
        }

        response = api_manager.auth_api.login_user(login_data, expected_status=[200, 201])
        response_data = response.json()

        assert "accessToken" in response_data
        assert response_data["user"]["email"] == registered_user["email"]

    def test_authenticate_user(self, api_manager: ApiManager, registered_user):
        """Тест получения токена"""
        token = api_manager.auth_api.authenticate(
            email=registered_user["email"],
            password=registered_user["password"]
        )

        assert token is not None
        assert len(token) > 20
        assert "Authorization" in api_manager.session.headers
        assert token in api_manager.session.headers["Authorization"]

        print(f"✓ Токен получен: {token[:30]}...")

    @allure.title("Тест регистрации пользователя с помощью Mock")
    @allure.severity(allure.severity_level.MINOR)
    @allure.label("qa_name", "Ivan Petrovich")
    def test_register_user_mock(self, api_manager: ApiManager, test_user: TestUser, mocker):
        with allure.step(" Мокаем метод register_user в auth_api"):
            mock_response = RegisterUserResponse(  # Фиктивный ответ
                id="id",
                email="email@email.com",
                fullName="fullName",
                verified=True,
                banned=False,
                roles=[Roles.SUPER_ADMIN],
                createdAt=str(datetime.datetime.now())
            )

            mocker.patch.object(
                api_manager.auth_api,  # Объект, который нужно замокать
                'register_user',  # Метод, который нужно замокать
                return_value=mock_response  # Фиктивный ответ
            )

        with allure.step("Вызываем метод, который должен быть замокан"):
            register_user_response = api_manager.auth_api.register_user(test_user)

        with allure.step("Проверяем, что ответ соответствует ожидаемому"):
            with allure.step("Проверка поля персональных данных"):  # обратите внимание на вложенность allure.step
                with check:
                    # Строка ниже выдаст исклющение и но выполнение теста продолжится
                    check.equal(register_user_response.fullName, "INCORRECT_NAME", "НЕСОВПАДЕНИЕ fullName")
                    check.equal(register_user_response.email, mock_response.email)

            with allure.step("Проверка поля banned"):
                with check("Проверка поля banned"):  # можно использовать вместо allure.step
                    check.equal(register_user_response.banned, mock_response.banned)