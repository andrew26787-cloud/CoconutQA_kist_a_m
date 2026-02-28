import pytest
from utils.data_generator import DataGenerator
from models.base_models import TestUser
from roles_constants.roles import Roles


class TestMovieDatabase:
    """Тесты для проверки синхронизации API и БД для фильмов"""

    def test_movie_lifecycle_in_db(self, super_admin, db_helper, request):
        """
        Тест проверяет:
        1. До создания фильма его нет в БД
        2. После создания через API фильм появляется в БД
        3. После удаления через API фильм исчезает из БД
        """
        # Генерируем данные для фильма
        movie_name = f"DB_Test_Movie_{DataGenerator.generate_random_string(8)}"
        movie_data = {
            "name": movie_name,
            "imageUrl": "https://test-image.url",
            "price": 100,
            "description": "Test movie for DB verification",
            "location": "SPB",
            "published": True,
            "genreId": 1
        }

        print(f"\n🔍 Тестируем фильм: {movie_name}")

        # 1. ПРОВЕРКА: фильма нет в БД до создания
        movie_in_db_before = db_helper.get_movie_by_name(movie_name)
        assert movie_in_db_before is None, "Фильм не должен существовать в БД до создания"
        print("✅ Фильм отсутствует в БД до создания")

        # 2. СОЗДАНИЕ: создаем фильм через API
        response = super_admin.api.movies_api.create_movie(movie_data)
        assert response.status_code == 201, f"Ошибка создания фильма: {response.status_code}"
        created_movie = response.json()
        movie_id = created_movie["id"]
        print(f"✅ Фильм создан через API с ID: {movie_id}")

        # Сохраняем ID для очистки на всякий случай
        if not hasattr(request.node, 'movie_ids'):
            request.node.movie_ids = []
        request.node.movie_ids.append(movie_id)

        # 3. ПРОВЕРКА: фильм появился в БД
        movie_in_db_after_create = db_helper.get_movie_by_id(movie_id)
        assert movie_in_db_after_create is not None, "Фильм должен появиться в БД после создания"

        # Проверяем соответствие данных
        assert movie_in_db_after_create.name == movie_data["name"]
        assert movie_in_db_after_create.price == movie_data["price"]
        assert movie_in_db_after_create.location == movie_data["location"]
        print(f"✅ Фильм найден в БД: {movie_in_db_after_create.name}")

        # 4. УДАЛЕНИЕ: удаляем фильм через API
        delete_response = super_admin.api.movies_api.delete_movie(movie_id, expected_status=200)
        assert delete_response.status_code == 200, f"Ошибка удаления фильма: {delete_response.status_code}"
        print("✅ Фильм удален через API")

        # 5. ПРОВЕРКА: фильм исчез из БД
        movie_in_db_after_delete = db_helper.get_movie_by_id(movie_id)
        assert movie_in_db_after_delete is None, "Фильм должен быть удален из БД"
        print("✅ Фильм отсутствует в БД после удаления")

        print("✓ Тест жизненного цикла фильма пройден успешно!")


    def test_multiple_movies_db_consistency(self, super_admin, db_helper, request):
        """
        Тест создания нескольких фильмов и проверка их наличия в БД
        """
        created_movies = []
        movies_count = 3

        print(f"\n🔍 Создаем {movies_count} тестовых фильмов")

        for i in range(movies_count):
            # Генерируем уникальное название для каждого фильма
            movie_name = f"Multi_Test_{i}_{DataGenerator.generate_random_string(6)}"
            movie_data = {
                "name": movie_name,
                "imageUrl": "https://test-image.url",
                "price": 100 + i * 50,
                "description": f"Test movie {i} for DB",
                "location": "SPB" if i % 2 == 0 else "MSK",
                "published": True,
                "genreId": 1
            }

            # Проверяем, что фильма еще нет в БД
            assert db_helper.get_movie_by_name(movie_name) is None, f"Фильм {movie_name} уже существует в БД"

            # Создаем через API
            response = super_admin.api.movies_api.create_movie(movie_data)
            assert response.status_code == 201
            movie_id = response.json()["id"]
            created_movies.append(movie_id)

            # Сохраняем для очистки
            if not hasattr(request.node, 'movie_ids'):
                request.node.movie_ids = []
            request.node.movie_ids.append(movie_id)

            # Проверяем, что фильм появился в БД
            movie_in_db = db_helper.get_movie_by_id(movie_id)
            assert movie_in_db is not None, f"Фильм {movie_name} не появился в БД"
            assert movie_in_db.name == movie_data["name"]
            assert movie_in_db.price == movie_data["price"]

            print(f"  ✅ Фильм {i+1}: {movie_name} (ID: {movie_id}) создан и проверен в БД")

        print(f"✓ Все {movies_count} фильмов успешно созданы и проверены в БД")


    def test_movie_data_consistency(self, super_admin, db_helper, request):
        """
        Тест проверяет соответствие данных между API и БД
        """
        # Создаем фильм с полным набором данных
        movie_name = f"Data_Test_{DataGenerator.generate_random_string(8)}"
        movie_data = {
            "name": movie_name,
            "imageUrl": "https://test-image.url",
            "price": 999,
            "description": "Detailed description for data consistency test",
            "location": "MSK",
            "published": True,
            "genreId": 1
        }

        print(f"\n🔍 Проверка соответствия данных для фильма: {movie_name}")

        # Создаем фильм через API
        response = super_admin.api.movies_api.create_movie(movie_data)
        assert response.status_code == 201
        api_response = response.json()
        movie_id = api_response["id"]

        # Сохраняем для очистки
        if not hasattr(request.node, 'movie_ids'):
            request.node.movie_ids = []
        request.node.movie_ids.append(movie_id)

        # Получаем данные из БД
        db_movie = db_helper.get_movie_by_id(movie_id)
        assert db_movie is not None, "Фильм не найден в БД"

        # Проверяем соответствие всех полей
        print("\n📊 Сравнение данных API и БД:")
        print(f"  Поле       | API Response | Database")
        print(f"  -----------|--------------|--------")

        comparisons = [
            ("name", api_response.get("name"), db_movie.name),
            ("price", api_response.get("price"), db_movie.price),
            ("description", api_response.get("description"), db_movie.description),
            ("location", api_response.get("location"), db_movie.location),
            ("published", api_response.get("published"), db_movie.published),
            ("genreId", api_response.get("genreId"), db_movie.genre_id),
        ]

        for field_name, api_value, db_value in comparisons:
            assert api_value == db_value, \
                f"Несоответствие поля {field_name}: API={api_value}, БД={db_value}"
            print(f"  {field_name:10} | {str(api_value):12} | {db_value}")

        # Проверяем наличие даты создания
        assert api_response.get("createdAt") is not None, "Поле createdAt отсутствует в ответе API"
        print(f"  createdAt  | {api_response.get('createdAt')} | присутствует")

        print("\n✅ Все данные соответствуют между API и БД")