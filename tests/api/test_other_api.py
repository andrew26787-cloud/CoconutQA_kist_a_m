import pytest
import allure
import random
from project.db_requester.models import AccountTransactionTemplate
from sqlalchemy.orm import Session
from sqlalchemy.exc import NoResultFound
from project.db_models.movie import MovieDBModel
from utils.data_generator import DataGenerator
from datetime import datetime


@allure.epic("Тестирование транзакций")
@allure.feature("Тестирование недостаточности средств")
@allure.story("Проверка ошибки при недостатке средств")
@allure.severity(allure.severity_level.CRITICAL)
@allure.label("qa_name", "Андрей")
@allure.title("Тест перевода денег с недостаточным балансом")
@allure.description("""
Тест проверяет, что при недостатке средств:
1. Возникает ошибка ValueError
2. Балансы в БД не меняются

Использует существующих пользователей Stan_2399 и Bob_6198.
""")
def test_accounts_transaction_template_insufficient_funds(db_session: Session):
    """
    Тест проверяет, что при недостатке средств:
    1. Возникает ошибка ValueError
    2. Балансы в БД не меняются

    Использует существующих пользователей Stan_2399 и Bob_6198.
    """
    # ====================================================================== Подготовка к тесту
    with allure.step("Поиск существующих пользователей в базе данных"):
        try:
            stan = db_session.query(AccountTransactionTemplate).filter_by(user="Stan_2399").one()
            bob = db_session.query(AccountTransactionTemplate).filter_by(user="Bob_6198").one()
            allure.attach(
                f"Найдены пользователи: Stan_2399 (баланс: {stan.balance}), Bob_6198 (баланс: {bob.balance})",
                name="Найденные пользователи",
                attachment_type=allure.attachment_type.TEXT
            )
        except NoResultFound:
            allure.attach(
                "Пользователи Stan_2399 или Bob_6198 не найдены в базе данных",
                name="Ошибка поиска",
                attachment_type=allure.attachment_type.TEXT
            )
            pytest.skip("Пользователи Stan_2399 или Bob_6198 не найдены в базе данных")

    # Сохраняем начальные балансы для сравнения
    initial_stan_balance = stan.balance
    initial_bob_balance = bob.balance

    allure.attach(
        f"Начальные балансы: Стен = {initial_stan_balance}, Боб = {initial_bob_balance}",
        name="Начальные балансы",
        attachment_type=allure.attachment_type.TEXT
    )

    def transfer_money(session, from_account, to_account, amount):
        """
        Переводит деньги с одного счета на другой.
        """
        with allure.step(f"Получение счетов из базы данных: {from_account} и {to_account}"):
            from_acc = session.query(AccountTransactionTemplate).filter_by(user=from_account).one()
            to_acc = session.query(AccountTransactionTemplate).filter_by(user=to_account).one()

        with allure.step(f"Проверка достаточности средств для перевода {amount}"):
            if from_acc.balance < amount:
                allure.attach(
                    f"Недостаточно средств. Баланс: {from_acc.balance}, требуется: {amount}",
                    name="Ошибка",
                    attachment_type=allure.attachment_type.TEXT
                )
                raise ValueError("Недостаточно средств на счете")

        with allure.step("Выполнение перевода"):
            from_acc.balance -= amount
            to_acc.balance += amount

        with allure.step("Сохранение изменений в базе данных"):
            session.commit()

    # ====================================================================== Тест
    transfer_amount = initial_stan_balance + 500

    with allure.step(f"Попытка перевести {transfer_amount} от Стена к Бобу"):
        print(f"\n🔍 Начальные балансы: Стен = {initial_stan_balance}, Боб = {initial_bob_balance}")
        print(f"💰 Попытка перевести {transfer_amount} от Стена к Бобу...")

    try:
        with allure.step("Выполнение функции transfer_money"):
            transfer_money(db_session, from_account=stan.user, to_account=bob.user, amount=transfer_amount)

        # Если дошли до сюда - тест упал
        allure.attach(
            "ОШИБКА: Перевод выполнен успешно, хотя должен был упасть",
            name="Неожиданный результат",
            attachment_type=allure.attachment_type.TEXT
        )
        pytest.fail("Ожидалась ошибка 'Недостаточно средств на счете', но перевод прошел успешно")

    except ValueError as e:
        with allure.step("Проверка ожидаемой ошибки"):
            assert str(e) == "Недостаточно средств на счете", f"Неожиданное сообщение: {e}"
            print(f"✅ Получена ожидаемая ошибка: {e}")

        with allure.step("Проверка, что балансы не изменились"):
            db_session.refresh(stan)
            db_session.refresh(bob)

            assert stan.balance == initial_stan_balance, \
                f"Баланс Стена изменился! Было: {initial_stan_balance}, стало: {stan.balance}"
            assert bob.balance == initial_bob_balance, \
                f"Баланс Боба изменился! Было: {initial_bob_balance}, стало: {bob.balance}"

            print(f"✅ Балансы не изменились: Стен = {stan.balance}, Боб = {bob.balance}")

            allure.attach(
                f"Балансы не изменились:\nСтен: {stan.balance}\nБоб: {bob.balance}",
                name="Результат проверки",
                attachment_type=allure.attachment_type.TEXT
            )

    except Exception as e:
        with allure.step("Откат транзакции при неожиданной ошибке"):
            db_session.rollback()
            allure.attach(
                f"Неожиданная ошибка: {e}",
                name="Ошибка",
                attachment_type=allure.attachment_type.TEXT
            )
        pytest.fail(f"Неожиданная ошибка: {e}")


def test_delete_movie(super_admin, db_session: Session):
    """
    Тест проверяет удаление фильма:
    1. Перед тестом убеждаемся, что фильм с данным ID существует в БД
    2. Если фильма нет - добавляем его напрямую в БД
    3. Удаляем фильм через API (используя super_admin с токеном)
    4. Проверяем, что фильм исчез из БД
    """
    # ====================================================================== Подготовка к тесту
    # ID фильма для теста (можно параметризовать)
    movie_id = 12345  # или другой тестовый ID

    print(f"\n🔍 Тестируем удаление фильма с ID: {movie_id}")

    # Проверяем, есть ли фильм в БД
    try:
        movie_in_db = db_session.query(MovieDBModel).filter(MovieDBModel.id == movie_id).one()
        print(f"✅ Фильм с ID {movie_id} найден в БД: {movie_in_db.name}")
    except NoResultFound:
        print(f"⚠ Фильм с ID {movie_id} не найден в БД. Создаем через SQL...")

        # Создаем тестовый фильм напрямую в БД
        test_movie = MovieDBModel(
            id=movie_id,
            name=f"Test_Movie_{DataGenerator.generate_random_string(8)}",
            price=100,
            description="Test movie for deletion",
            image_url="https://test-image.url",
            location="SPB",
            published=True,
            rating=0,
            genre_id=1,
            created_at=datetime.now()
        )

        db_session.add(test_movie)
        db_session.commit()
        print(f"✅ Фильм с ID {movie_id} создан в БД")

        # Обновляем объект для дальнейшего использования
        movie_in_db = test_movie

    # ====================================================================== Тест
    print(f"🗑️ Отправляем запрос на удаление фильма ID {movie_id}...")

    response = super_admin.api.movies_api.delete_movie(movie_id, expected_status=200)
    assert response.status_code == 200, f"Ошибка удаления фильма: {response.status_code}"
    print("✅ Фильм успешно удален через API")

    # Проверяем, что фильм действительно удален из БД
    movie_after_delete = db_session.query(MovieDBModel).filter(MovieDBModel.id == movie_id).first()
    assert movie_after_delete is None, f"Фильм с ID {movie_id} все еще существует в БД после удаления"
    print(f"✅ Фильм с ID {movie_id} отсутствует в БД - проверка пройдена")

    print("✓ Тест удаления фильма пройден успешно!")