import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from constants import LOGIN_ENDPOINT
from tests.api.api_manager import ApiManager
from utils.data_generator import DataGenerator

class TestLoginNegative:


    def test_login_wrong_password(self, api_manager: ApiManager, test_user_negative):

        login_data = {
            "email": test_user_negative["email"],
            "password": test_user_negative["password"] + "123De"
        }

        response = api_manager.auth_api.login_user(login_data, expected_status=401)

        assert response.status_code == 401, \
            f"Ожидался статус 401, но получен {response.status_code}"
        assert response.text, "Тело ответа пустое"

        response_data = response.json()
        assert "message" in response_data or "error" in response_data, "Сообщение об ошибке отсутствует"

    @pytest.mark.slow
    def test_login_nonexistent_email(self, api_manager: ApiManager):
        login_data = {
            "email": DataGenerator.generate_random_email(),
            "password": "SomePassword123"
        }

        response = api_manager.auth_api.login_user(login_data, expected_status=[401, 500])

        assert response.status_code in [401, 500], \
            f"Ожидался статус 401 или 500, но получен {response.status_code}"

        assert response.text, "Тело ответа пустое"

        response_data = response.json()
        assert "message" in response_data or "error" in response_data, "Сообщение об ошибке отсутствует"

        # Дополнительная информация для отладки
        print(f"✅ Получен ожидаемый статус ошибки: {response.status_code}")

    @pytest.mark.slow
    def test_login_empty_body(self, api_manager: ApiManager):
        response = api_manager.auth_api.send_request(
            method="POST",
            endpoint=LOGIN_ENDPOINT,
            data=None,
            expected_status=[401, 500]
        )

        print(f"Status code: {response.status_code}")
        print(f"Response body: {response.text}")

        assert response.status_code in [401, 500], \
            f"Ожидался статус 401 или 500, но получен {response.status_code}"
        assert response.text, "Тело ответа пустое"

        response_data = response.json()
        assert "message" in response_data or "error" in response_data, "Сообщение об ошибке отсутствует"