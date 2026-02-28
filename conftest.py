import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from faker import Faker
import pytest
import requests
from constants import BASE_URL, REGISTER_ENDPOINT, LOGIN_ENDPOINT, HEADERS, ADMIN_EMAIL, ADMIN_PASSWORD
from custom_requester.custom_requester import CustomRequester
from utils.data_generator import DataGenerator
from tests.api.api_manager import ApiManager
from entities.user import User
from resources.user_creds import SuperAdminCreds
from roles_constants.roles import Roles
from pydantic import BaseModel, Field, field_validator, ValidationInfo
from models.base_models import TestUser
from sqlalchemy.orm import Session
from project.db_requester.db_client import get_db_session
from project.db_requester.db_helpers import DBHelper

faker = Faker()


@pytest.fixture(scope="session")
def session():
    """Фикстура для создания HTTP-сессии."""
    http_session = requests.Session()
    yield http_session
    http_session.close()


@pytest.fixture(scope="session")
def api_manager(session):
    """Фикстура для создания экземпляра ApiManager."""
    return ApiManager(session)


@pytest.fixture
def test_user() -> TestUser:
    random_password = DataGenerator.generate_random_password()

    return TestUser(
        email=DataGenerator.generate_random_email(),
        fullName=DataGenerator.generate_random_name(),
        password=random_password,
        passwordRepeat=random_password,
        roles=[Roles.USER.value]
    )


@pytest.fixture(scope="function")
def registered_user(api_manager, test_user):
    """
    Фикстура для регистрации и получения данных зарегистрированного пользователя.
    """
    # Используем новый метод для подготовки данных
    user_data = test_user.model_dump_for_api()

    response = api_manager.auth_api.register_user(user_data)

    if response.status_code == 409:
        print(f"⚠ Пользователь {test_user.email} уже существует, выполняем логин")
        login_data = {
            "email": test_user.email,
            "password": test_user.password
        }
        login_response = api_manager.auth_api.login_user(login_data, expected_status=[200, 201])
        user_data_from_response = login_response.json()["user"]

        registered_user = {
            "email": test_user.email,
            "fullName": test_user.fullName,
            "password": test_user.password,
            "passwordRepeat": test_user.password,
            "roles": [Roles.USER.value],
            "id": user_data_from_response["id"]
        }
        return registered_user

    assert response.status_code == 201, f"Ошибка регистрации: {response.status_code}"
    response_data = response.json()

    registered_user = {
        "email": test_user.email,
        "fullName": test_user.fullName,
        "password": test_user.password,
        "passwordRepeat": test_user.password,
        "roles": [Roles.USER.value],
        "id": response_data["id"]
    }
    return registered_user


@pytest.fixture
def test_user_negative(api_manager):
    """
    Фикстура создает и регистрирует пользователя для негативных тестов.
    """
    random_email = DataGenerator.generate_random_email()
    random_name = DataGenerator.generate_random_name()
    random_password = DataGenerator.generate_random_password()

    user_negative = {
        "email": random_email,
        "fullName": random_name,
        "password": random_password,
        "passwordRepeat": random_password,
        "roles": [Roles.USER.value]
    }

    response = api_manager.auth_api.register_user(user_negative)
    assert response.status_code == 201, f"Ошибка регистрации пользователя: {response.status_code}"

    return {
        "email": user_negative["email"],
        "password": user_negative["password"]
    }

@pytest.fixture(autouse=True)
def cleanup_user_after_test(request, api_manager):
    """
    Автоматическая очистка пользователя после теста, если был создан.
    """
    yield
    if hasattr(request.node, 'user_id'):
        user_id = request.node.user_id
        api_manager.user_api.clean_up_user(user_id)


@pytest.fixture
def user_session():
    user_pool = []

    def _create_user_session():
        session = requests.Session()
        user_session = ApiManager(session)
        user_pool.append(user_session)
        return user_session

    yield _create_user_session

    for user in user_pool:
        user.close_session()

@pytest.fixture
def super_admin(user_session):
    new_session = user_session()

    super_admin = User(
        SuperAdminCreds.USERNAME,
        SuperAdminCreds.PASSWORD,
        [Roles.SUPER_ADMIN.value],
        new_session)

    super_admin.api.auth_api.authenticate(*super_admin.creds)
    return super_admin

@pytest.fixture(autouse=True)
def cleanup_movies_after_test(request, super_admin):
    """
    Автоматическая очистка созданных фильмов после теста.
    """
    yield
    if hasattr(request.node, 'movie_ids'):
        for movie_id in request.node.movie_ids:
            try:
                # Удаляем без проверки статуса (expected_status=None)
                super_admin.api.movies_api.delete_movie(movie_id, expected_status=None)
                print(f"✓ Фильм {movie_id} удален или уже не существовал")
            except Exception as e:
                print(f"⚠ Не удалось удалить фильм {movie_id}: {e}")


@pytest.fixture(scope="session")
def admin_auth_session(api_manager):
    """
    Фикстура для авторизации администратора.
    Возвращает api_manager с токеном администратора.
    """
    login_data = {
        "email": ADMIN_EMAIL,
        "password": ADMIN_PASSWORD
    }

    # Убираем explicit expected_status, используем дефолтный [200, 201]
    response = api_manager.auth_api.login_user(login_data)
    token = response.json().get("accessToken")

    # Добавляем токен в заголовки
    api_manager.session.headers.update({"Authorization": f"Bearer {token}"})

    api_manager.auth_api._update_session_headers(Authorization=f"Bearer {token}")
    api_manager.movies_api._update_session_headers(Authorization=f"Bearer {token}")
    api_manager.user_api._update_session_headers(Authorization=f"Bearer {token}")

    return api_manager


@pytest.fixture(scope="function")
def creation_user_data(test_user):
    user_data = test_user.model_dump()
    user_data.update({
        "verified": True,
        "banned": False
    })
    return user_data


@pytest.fixture
def common_user(user_session, super_admin, creation_user_data):
    new_session = user_session()

    user_data = creation_user_data.copy()

    common_user = User(
        user_data['email'],
        user_data['password'],
        [Roles.USER.value],
        new_session)

    response = super_admin.api.user_api.create_user(user_data)
    assert response.status_code == 201, f"Не удалось создать common_user: {response.text}"

    common_user.api.auth_api.authenticate(*common_user.creds)
    return common_user


@pytest.fixture
def admin_user(user_session, super_admin, creation_user_data):
    new_session = user_session()

    admin_data = creation_user_data.copy()
    admin_data['roles'] = [Roles.ADMIN.value]  # Правильно ли это?

    # Добавьте принты для отладки
    print(f"🔍 Создаем ADMIN с данными: {admin_data}")

    response = super_admin.api.user_api.create_user(admin_data)
    print(f"🔍 Статус создания: {response.status_code}")
    print(f"🔍 Ответ: {response.text}")

    assert response.status_code == 201, f"Не удалось создать ADMIN: {response.text}"
    user_data = response.json()

    admin_user = User(
        admin_data['email'],
        admin_data['password'],
        [Roles.ADMIN.value],
        new_session)

    admin_user.id = user_data['id']

    # Проверяем, какие роли пришли в ответе
    print(f"🔍 Роли в ответе: {user_data.get('roles')}")

    admin_user.api.auth_api.authenticate(*admin_user.creds)
    return admin_user


@pytest.fixture
def registration_user_data() -> TestUser:
    random_password = DataGenerator.generate_random_password()

    return TestUser(
        email=DataGenerator.generate_random_email(),
        fullName=DataGenerator.generate_random_name(),
        password=random_password,
        passwordRepeat=random_password,
        roles=[Roles.USER.value]
    )


@pytest.fixture(scope="module")
def db_session() -> Session:
    """
    Фикстура, которая создает и возвращает сессию для работы с базой данных
    После завершения теста сессия автоматически закрывается
    """
    db_session = get_db_session()
    yield db_session
    db_session.close()


@pytest.fixture(scope="function")
def db_helper(db_session) -> DBHelper:
    """
    Фикстура для экземпляра хелпера
    """
    db_helper = DBHelper(db_session)
    return db_helper


@pytest.fixture(scope="function")
def created_test_user(db_helper):
    """
    Фикстура, которая создает тестового пользователя в БД
    и удаляет его после завершения теста
    """
    user = db_helper.create_test_user(DataGenerator.generate_user_data())
    yield user
    # Cleanup после теста
    if db_helper.get_user_by_id(user.id):
        db_helper.delete_user(user)