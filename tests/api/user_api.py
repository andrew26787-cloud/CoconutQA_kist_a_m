from custom_requester.custom_requester import CustomRequester
from models.base_models import TestUser, RegisterUserResponse
from typing import Union, Dict, Any


class UserAPI(CustomRequester):
    """
    Класс для работы с API пользователей.
    """

    def __init__(self, session):
        super().__init__(session=session, base_url="https://auth.dev-cinescope.coconutqa.ru/")

    def create_user(self, user_data: Union[TestUser, Dict[str, Any]], expected_status=201):
        """
        Создание нового пользователя.
        :param user_data: Данные пользователя (модель TestUser или словарь)
        :param expected_status: Ожидаемый статус-код
        """
        return self.send_request(
            method="POST",
            endpoint="/user",
            data=user_data,
            expected_status=expected_status
        )

    def get_user_info(self, user_id: str, expected_status=200):
        """
        Получение информации о пользователе.
        :param user_id: ID пользователя.
        :param expected_status: Ожидаемый статус-код.
        """
        return self.send_request(
            method="GET",
            endpoint=f"/user/{user_id}",
            expected_status=expected_status
        )

    def delete_user(self, user_id: str, expected_status=204):
        """
        Удаление пользователя по ID.
        :param user_id: ID пользователя.
        :param expected_status: Ожидаемый статус-код (обычно 204 No Content).
        """
        return self.send_request(
            method="DELETE",
            endpoint=f"/user/{user_id}",
            expected_status=expected_status
        )

    def clean_up_user(self, user_id: str):
        """
        Очистка данных после теста - удаление пользователя.
        :param user_id: ID пользователя для удаления.
        """
        try:
            self.delete_user(user_id, expected_status=204)
            print(f"✓ Пользователь {user_id} успешно удален")
        except Exception as e:
            print(f"⚠ Не удалось удалить пользователя {user_id}: {e}")