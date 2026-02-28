from custom_requester.custom_requester import CustomRequester
from constants import LOGIN_ENDPOINT, REGISTER_ENDPOINT
from models.base_models import TestUser, RegisterUserResponse
from typing import Union, Dict, Any


class AuthAPI(CustomRequester):
    """
    Класс для работы с аутентификацией.
    """

    def __init__(self, session):
        super().__init__(session=session, base_url="https://auth.dev-cinescope.coconutqa.ru/")

    def register_user(self, user_data: Union[TestUser, Dict[str, Any]], expected_status=201):
        """
        Регистрация нового пользователя.
        :param user_data: Данные пользователя (модель TestUser или словарь)
        :param expected_status: Ожидаемый статус-код
        """
        return self.send_request(
            method="POST",
            endpoint=REGISTER_ENDPOINT,
            data=user_data,
            expected_status=expected_status
        )

    def login_user(self, login_data: Dict[str, str], expected_status=None):
        """
        Авторизация пользователя.
        :param login_data: Данные для логина (email, password)
        :param expected_status: Ожидаемый статус-код (по умолчанию [200, 201])
        """
        if expected_status is None:
            expected_status = [200, 201]

        return self.send_request(
            method="POST",
            endpoint=LOGIN_ENDPOINT,
            data=login_data,
            expected_status=expected_status
        )

    def authenticate(self, email: str, password: str, expected_status=None) -> str:
        """
        Авторизация и получение токена.
        :param email: Email пользователя
        :param password: Пароль пользователя
        :param expected_status: Ожидаемый статус-код
        :return: Токен доступа
        """
        login_data = {
            "email": email,
            "password": password
        }
        if expected_status is None:
            expected_status = [200, 201]

        response = self.login_user(login_data, expected_status).json()

        if "accessToken" not in response:
            raise KeyError("Токен доступа отсутствует в ответе")

        token = response["accessToken"]
        self._update_session_headers(**{"Authorization": f"Bearer {token}"})
        return token