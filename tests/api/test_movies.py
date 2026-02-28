import pytest
from utils.data_generator import DataGenerator
from roles_constants.roles import Roles


class TestMoviesWithDifferentRoles:
    """Тесты для Movies API с разными ролями"""

    # ===== ТЕСТЫ С ADMIN (полный доступ) =====

    def test_admin_get_movies_list(self, admin_user):
        """Тест: ADMIN получает список фильмов"""
        response = admin_user.api.movies_api.get_movies()
        movies = response.json()

        assert response.status_code == 200, f"Ожидался 200, получен {response.status_code}"
        assert isinstance(movies, list) or "movies" in movies, "Неверный формат ответа"

        print(f"✓ ADMIN получил список фильмов")

    def test_admin_create_movie(self, super_admin, request):
        """Тест: ADMIN создает фильм"""
        unique_name = f"Admin_{DataGenerator.generate_random_string(8)}"

        movie_data = {
            "name": unique_name,
            "imageUrl": "https://image.url",
            "price": 100,
            "description": "Фильм созданный ADMIN",
            "location": "SPB",
            "published": True,
            "genreId": 1
        }

        response = super_admin.api.movies_api.create_movie(movie_data)
        created_movie = response.json()

        assert response.status_code == 201
        assert "id" in created_movie
        assert created_movie["name"] == movie_data["name"]

        print(f"✓ ADMIN создал фильм с ID: {created_movie['id']}")

        # Сохраняем ID для очистки
        movie_id = created_movie["id"]
        if not hasattr(request.node, 'movie_ids'):
            request.node.movie_ids = []
        request.node.movie_ids.append(movie_id)

    @pytest.mark.slow
    def test_admin_get_movie_by_id(self, super_admin, request):
        """Тест: ADMIN получает фильм по ID"""
        # Создаем фильм
        unique_name = f"Admin_Get_{DataGenerator.generate_random_string(8)}"
        movie_data = {
            "name": unique_name,
            "imageUrl": "https://image.url",
            "price": 100,
            "description": "Фильм для получения по ID",
            "location": "SPB",
            "published": True,
            "genreId": 1
        }

        create_response = super_admin.api.movies_api.create_movie(movie_data)
        movie_id = create_response.json()["id"]

        # Сохраняем ID для очистки
        if not hasattr(request.node, 'movie_ids'):
            request.node.movie_ids = []
        request.node.movie_ids.append(movie_id)

        # Получаем фильм по ID
        response = super_admin.api.movies_api.get_movie_by_id(movie_id)
        movie = response.json()

        assert response.status_code == 200
        assert movie["id"] == movie_id
        assert movie["name"] == movie_data["name"]

        print(f"✓ ADMIN получил фильм '{movie['name']}' по ID")

    def test_admin_update_movie(self, super_admin, request):
        """Тест: ADMIN обновляет фильм"""
        # Создаем фильм
        unique_name = f"Admin_Update_{DataGenerator.generate_random_string(8)}"
        movie_data = {
            "name": unique_name,
            "imageUrl": "https://image.url",
            "price": 100,
            "description": "Фильм для обновления",
            "location": "SPB",
            "published": True,
            "genreId": 1
        }

        create_response = super_admin.api.movies_api.create_movie(movie_data)
        movie_id = create_response.json()["id"]

        # Сохраняем ID для очистки
        if not hasattr(request.node, 'movie_ids'):
            request.node.movie_ids = []
        request.node.movie_ids.append(movie_id)

        # Обновляем данные
        updated_data = {
            "price": 1500,
            "location": "MSK",
        }

        response = super_admin.api.movies_api.update_movie(movie_id, updated_data)
        updated_movie = response.json()

        assert response.status_code == 200
        assert updated_movie["price"] == updated_data["price"]
        assert updated_movie["location"] == updated_data["location"]

        print(f"✓ ADMIN обновил фильм: цена={updated_movie['price']}, локация={updated_movie['location']}")

    def test_admin_delete_movie(self, super_admin):
        """Тест: ADMIN удаляет фильм"""
        unique_name = f"Admin_Delete_{DataGenerator.generate_random_string(8)}"
        movie_data = {
            "name": unique_name,
            "imageUrl": "https://image.url",
            "price": 100,
            "description": "Фильм для удаления",
            "location": "SPB",
            "published": True,
            "genreId": 1
        }

        create_response = super_admin.api.movies_api.create_movie(movie_data)
        movie_id = create_response.json()["id"]

        # Удаляем фильм
        delete_response = super_admin.api.movies_api.delete_movie(movie_id, expected_status=200)
        assert delete_response.status_code == 200

        # Проверяем, что фильм действительно удален
        get_response = super_admin.api.movies_api.get_movie_by_id(movie_id, expected_status=404)
        assert get_response.status_code == 404

        print(f"✓ ADMIN удалил фильм с ID {movie_id}")

    # ===== ТЕСТЫ С USER (ограниченный доступ) =====

    @pytest.mark.slow
    def test_user_can_get_movies_list(self, common_user):
        """Позитивный тест: USER может просматривать список фильмов"""
        response = common_user.api.movies_api.get_movies()

        assert response.status_code == 200, f"Ожидался 200, получен {response.status_code}"
        print(f"✓ USER получил список фильмов")

    def test_user_cannot_create_movie(self, common_user):
        """Негативный тест: USER НЕ может создавать фильмы"""
        unique_name = f"User_{DataGenerator.generate_random_string(8)}"
        movie_data = {
            "name": unique_name,
            "imageUrl": "https://image.url",
            "price": 100,
            "description": "Попытка USER создать фильм",
            "location": "SPB",
            "published": True,
            "genreId": 1
        }

        response = common_user.api.movies_api.create_movie(movie_data, expected_status=403)

        # Проверяем, что доступ запрещен
        assert response.status_code in [401, 403], \
            f"Ожидался 401 или 403, получен {response.status_code}"

        print(f"✓ USER не может создать фильм (получен {response.status_code})")

    @pytest.mark.slow
    def test_user_can_get_movie_by_id(self, common_user, super_admin, request):
        """Позитивный тест: USER может просматривать фильм по ID"""
        unique_name = f"For_User_View_{DataGenerator.generate_random_string(8)}"
        movie_data = {
            "name": unique_name,
            "imageUrl": "https://image.url",
            "price": 100,
            "description": "Фильм для просмотра USER-ом",
            "location": "SPB",
            "published": True,
            "genreId": 1
        }

        # SUPER_ADMIN создает фильм
        create_response = super_admin.api.movies_api.create_movie(movie_data)
        assert create_response.status_code == 201
        movie_id = create_response.json()["id"]

        # Сохраняем ID для очистки
        if not hasattr(request.node, 'movie_ids'):
            request.node.movie_ids = []
        request.node.movie_ids.append(movie_id)

        # USER получает фильм по ID
        response = common_user.api.movies_api.get_movie_by_id(movie_id)
        assert response.status_code == 200

        print(f"✓ USER может просматривать фильм {movie_id}")

    def test_user_cannot_update_movie(self, common_user, super_admin, request):
        """Негативный тест: USER НЕ может обновлять фильмы"""
        # ADMIN создает фильм
        unique_name = f"For_User_Update_{DataGenerator.generate_random_string(8)}"
        movie_data = {
            "name": unique_name,
            "imageUrl": "https://image.url",
            "price": 100,
            "description": "Фильм для попытки обновления USER-ом",
            "location": "SPB",
            "published": True,
            "genreId": 1
        }

        create_response = super_admin.api.movies_api.create_movie(movie_data)
        movie_id = create_response.json()["id"]

        # Сохраняем ID для очистки
        if not hasattr(request.node, 'movie_ids'):
            request.node.movie_ids = []
        request.node.movie_ids.append(movie_id)

        # USER пытается обновить
        update_data = {"price": 999}
        response = common_user.api.movies_api.update_movie(movie_id, update_data, expected_status=403)

        assert response.status_code in [401, 403], \
            f"Ожидался 401 или 403, получен {response.status_code}"

        print(f"✓ USER не может обновить фильм (получен {response.status_code})")

    def test_user_cannot_delete_movie(self, common_user, super_admin, request):
        """Негативный тест: USER НЕ может удалять фильмы"""
        # ADMIN создает фильм
        unique_name = f"For_User_Delete_{DataGenerator.generate_random_string(8)}"
        movie_data = {
            "name": unique_name,
            "imageUrl": "https://image.url",
            "price": 100,
            "description": "Фильм для попытки удаления USER-ом",
            "location": "SPB",
            "published": True,
            "genreId": 1
        }

        create_response = super_admin.api.movies_api.create_movie(movie_data)
        movie_id = create_response.json()["id"]

        # Сохраняем ID для очистки
        if not hasattr(request.node, 'movie_ids'):
            request.node.movie_ids = []
        request.node.movie_ids.append(movie_id)

        # USER пытается удалить
        response = common_user.api.movies_api.delete_movie(movie_id, expected_status=403)

        assert response.status_code in [401, 403], \
            f"Ожидался 401 или 403, получен {response.status_code}"

        print(f"✓ USER не может удалить фильм (получен {response.status_code})")

    # ===== ОБЩИЕ НЕГАТИВНЫЕ ТЕСТЫ (не зависят от роли) =====
    def test_create_movie_without_title(self, super_admin):
        """Негативный тест: создание фильма без названия"""
        movie_data = {
            "imageUrl": "https://image.url",
            "price": 100,
            "description": "Описание фильма",
            "location": "SPB",
            "published": True,
            "genreId": 1
        }

        response = super_admin.api.movies_api.create_movie(movie_data, expected_status=400)

        assert response.status_code == 400
        print("✓ Создание фильма без названия возвращает 400")

    def test_update_nonexistent_movie(self, super_admin):
        """Негативный тест: обновление несуществующего фильма"""
        nonexistent_id = 99999999
        movie_data = {
            "name": "Inception",
            "imageUrl": "https://image.url",
            "price": 100,
            "description": "Описание фильма",
            "location": "SPB",
            "published": True,
            "genreId": 1
        }

        response = super_admin.api.movies_api.update_movie(nonexistent_id, movie_data, expected_status=404)

        assert response.status_code == 404
        print("✓ Обновление несуществующего фильма возвращает 404")

    def test_delete_nonexistent_movie(self, super_admin):
        """Негативный тест: удаление несуществующего фильма"""
        nonexistent_id = 99999999

        response = super_admin.api.movies_api.delete_movie(nonexistent_id, expected_status=404)

        assert response.status_code == 404
        print("✓ Удаление несуществующего фильма возвращает 404")