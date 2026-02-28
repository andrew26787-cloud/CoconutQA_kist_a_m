import random
import string
from faker import Faker
faker = Faker()



class DataGenerator:

    @staticmethod
    def generate_random_email():
        random_string = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
        return f"kek{random_string}@gmail.com"


    @staticmethod
    def generate_random_name():
        return f"{faker.first_name()} {faker.last_name()}"



    @staticmethod
    def generate_random_password():
        """
        Генерация пароля, соответствующего требованиям:
        - Минимум 1 буква.
        - Минимум 1 цифра.
        - Допустимые символы.
        - Длина от 8 до 20 символов.
        """
        # Гарантируем наличие хотя бы одной буквы и одной цифры
        letters = random.choice(string.ascii_letters)  # Одна буква
        digits = random.choice(string.digits)  # Одна цифра

        # Дополняем пароль случайными символами из допустимого набора
        special_chars = "?@#$%^&*|:"
        all_chars = string.ascii_letters + string.digits + special_chars
        remaining_length = random.randint(6, 18)  # Остальная длина пароля
        remaining_chars = ''.join(random.choices(all_chars, k=remaining_length))

        # Перемешиваем пароль для рандомизации
        password = list(letters + digits + remaining_chars)
        random.shuffle(password)

        return ''.join(password)

    @staticmethod
    def generate_movie_data():
        """Генерация данных для фильма"""
        return {
            "name": f"Test_Movie_{DataGenerator.generate_random_string(8)}",
            "imageUrl": "https://test-image.url",
            "price": 100,
            "description": "Test movie description",
            "location": "SPB",
            "published": True,
            "genreId": 1
        }


    @staticmethod
    def generate_invalid_movie_data():
        """
        Генерация некорректных данных для фильма (для негативных тестов).
        """
        return {
            "title": "",  # Пустой заголовок
            "description": "x" * 500,  # Слишком длинное описание
            "year": 2500,  # Некорректный год
            "duration_minutes": -30,  # Отрицательная длительность
            "rating": 15.5  # Слишком высокий рейтинг
        }

    @staticmethod
    def generate_random_string(length=8):
        """
        Генерация случайной строки из букв и цифр.
        :param length: длина строки
        :return: случайная строка
        """
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))


    @staticmethod
    def generate_user_data() -> dict:
        """Генерирует данные для тестового пользователя"""
        from uuid import uuid4
        import datetime

        return {
            'id': f'{uuid4()}',  # генерируем UUID как строку
            'email': DataGenerator.generate_random_email(),
            'full_name': DataGenerator.generate_random_name(),
            'password': DataGenerator.generate_random_password(),
            'created_at': datetime.datetime.now(),
            'updated_at': datetime.datetime.now(),
            'verified': False,
            'banned': False,
            'roles': '{USER}'
        }