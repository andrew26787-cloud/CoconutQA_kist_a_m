from custom_requester.custom_requester import CustomRequester
from constants import BASE_URL, MOVIES_ENDPOINT


class MoviesAPI(CustomRequester):
    """
    Простой класс для работы с API фильмов.
    """

    def __init__(self, session):
        base_api_url = "https://api.dev-cinescope.coconutqa.ru"
        super().__init__(session=session, base_url=base_api_url)

    def get_movies(self, params=None, expected_status=200):
        """Получение списка фильмов с фильтрацией"""
        return self.send_request(
            method="GET",
            endpoint=MOVIES_ENDPOINT,
            data=params,
            expected_status=expected_status
        )

    def get_movie_by_id(self, movie_id, expected_status=200):
        """Получение фильма по ID"""
        return self.send_request(
            method="GET",
            endpoint=f"{MOVIES_ENDPOINT}/{movie_id}",
            expected_status=expected_status
        )

    def create_movie(self, movie_data, expected_status=201):
        """Создание нового фильма"""
        return self.send_request(
            method="POST",
            endpoint=MOVIES_ENDPOINT,
            data=movie_data,
            expected_status=expected_status
        )

    def update_movie(self, movie_id, movie_data, expected_status=200):
        """Обновление фильма"""
        return self.send_request(
            method="PATCH",
            endpoint=f"{MOVIES_ENDPOINT}/{movie_id}",
            data=movie_data,
            expected_status=expected_status
        )

    def delete_movie(self, movie_id, expected_status=200):
        """Удаление фильма"""
        return self.send_request(
            method="DELETE",
            endpoint=f"{MOVIES_ENDPOINT}/{movie_id}",
            expected_status=expected_status
        )

    def update_auth_token(self, token):
        """Обновление токена авторизации"""
        self._update_session_headers(**{"Authorization": f"Bearer {token}"})