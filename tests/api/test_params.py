import pytest
from utils.data_generator import DataGenerator
from roles_constants.roles import Roles


class TestMovieDeletion:
    """Тесты для проверки удаления фильмов с разными ролями"""

    @pytest.fixture
    def create_test_movie(self, super_admin):
        """Фикстура для создания тестового фильма"""
        movie_data = {
            "name": f"Delete_Test_{DataGenerator.generate_random_string(8)}",
            "imageUrl": "https://image.url",
            "price": 100,
            "description": "Фильм для тестирования удаления",
            "location": "SPB",
            "published": True,
            "genreId": 1
        }

        response = super_admin.api.movies_api.create_movie(movie_data)
        assert response.status_code == 201, "Не удалось создать тестовый фильм"
        movie_id = response.json()["id"]

        yield movie_id

        # Очистка на всякий случай (если тест упал и фильм не удалился)
        try:
            super_admin.api.movies_api.delete_movie(movie_id, expected_status=200)
        except:
            pass

    @pytest.mark.parametrize("user_fixture,expected_status,description", [
        # Только SUPER_ADMIN может удалять (по документации)
        ("super_admin", 200, "SUPER_ADMIN должен успешно удалить фильм"),
        ("admin_user", 403, "ADMIN НЕ может удалять фильмы"),
        ("common_user", 403, "USER НЕ может удалять фильмы"),
    ], ids=["super_admin_can_delete", "admin_cannot_delete", "user_cannot_delete"])
    def test_movie_deletion_by_role(self, request, user_fixture, expected_status, description, create_test_movie):
        """
        Параметризованный тест проверки удаления фильмов разными ролями.
        По документации только SUPER_ADMIN может удалять фильмы.
        """
        movie_id = create_test_movie
        print(f"\n🔍 {description}")
        print(f"   Фильм ID: {movie_id}")

        # Получаем пользователя по имени фикстуры
        user = request.getfixturevalue(user_fixture)

        # Пытаемся удалить фильм
        response = user.api.movies_api.delete_movie(movie_id, expected_status=expected_status)

        # Проверяем статус ответа
        assert response.status_code == expected_status, \
            f"Ожидался статус {expected_status}, получен {response.status_code}"

        # Если удаление должно было быть успешным (200), проверяем что фильм действительно удален
        if expected_status == 200:
            get_response = user.api.movies_api.get_movie_by_id(movie_id, expected_status=404)
            assert get_response.status_code == 404, "Фильм должен быть удален"
            print(f"   ✅ Фильм успешно удален")
        else:
            print(f"   ✅ Доступ запрещен (получен {response.status_code})")