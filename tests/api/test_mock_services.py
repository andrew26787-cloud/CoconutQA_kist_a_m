import datetime
import pytz
import requests
from pydantic import BaseModel, Field, ConfigDict
from unittest.mock import Mock
from pytest_mock import MockerFixture
from constants import BASE_URL, HEADERS, REGISTER_ENDPOINT, LOGIN_ENDPOINT
from custom_requester.custom_requester import CustomRequester
from tests.api.api_manager import ApiManager
from roles_constants.roles import Roles
from models.base_models import RegisterUserResponse, TestUser


# Модель Pydantic для ответа сервера worldclockapi
class WorldClockResponse(BaseModel):
    id: str = Field(alias="$id")
    currentDateTime: str
    utcOffset: str
    isDayLightSavingsTime: bool
    dayOfTheWeek: str
    timeZoneName: str
    currentFileTime: int
    ordinalDate: str
    serviceResponse: None

    model_config = ConfigDict(
        populate_by_name=True
    )


# Модель для запроса к сервису TodayIsHoliday
class DateTimeRequest(BaseModel):
    currentDateTime: str  # Формат: "2025-02-13T21:43Z"


# Модель для ответа от сервиса TodayIsHoliday
class WhatIsTodayResponse(BaseModel):
    message: str


# Функция выполняющая запрос в сервис worldclockapi для получения текущей даты
def get_worldclockap_time() -> WorldClockResponse:
    response = requests.get("http://worldclockapi.com/api/json/utc/now")
    assert response.status_code == 200, "Удаленный сервис недоступен"
    return WorldClockResponse(**response.json())


# Stub для функции get_worldclockap_time
def stub_get_worldclockap_time():
    """Stub-функция, возвращающая фиксированную дату"""
    class StubWorldClockResponse:
        def __init__(self):
            self.currentDateTime = "2025-05-09T00:00Z"
    return StubWorldClockResponse()


# ✅ ВЫНОСИМ ФУНКЦИЮ НА УРОВЕНЬ МОДУЛЯ
def get_fake_worldclockap_time() -> WorldClockResponse:
    """Функция для получения времени из фейкового сервиса"""
    response = requests.get("http://127.0.0.1:16001/fake/worldclockapi/api/json/utc/now")
    assert response.status_code == 200, "Удаленный сервис недоступен"
    return WorldClockResponse(**response.json())


class TestTodayIsHolidayServiceAPI:
    """Тесты для сервиса определения праздников"""

    def test_worldclockap(self, mocker):
        """Проверка работоспособности сервиса worldclockap с моком"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "$id": "1",
            "currentDateTime": datetime.datetime.now(pytz.utc).strftime("%Y-%m-%dT%H:%MZ"),
            "utcOffset": "00:00",
            "isDayLightSavingsTime": False,
            "dayOfTheWeek": "Wednesday",
            "timeZoneName": "UTC",
            "currentFileTime": 1324567890123,
            "ordinalDate": "2025-1",
            "serviceResponse": None
        }

        mocker.patch('requests.get', return_value=mock_response)

        world_clock_response = get_worldclockap_time()
        current_date_time = world_clock_response.currentDateTime
        print(f"Текущая дата и время: {current_date_time=}")

        assert current_date_time == datetime.datetime.now(pytz.utc).strftime("%Y-%m-%dT%H:%MZ"), "Дата не совпадает"

    def test_what_is_today_by_mock(self, mocker: MockerFixture):
        """Тест с использованием Mock - проверка 1 января"""
        mock_response = Mock()
        mock_response.currentDateTime = "2025-01-01T00:00Z"

        mocker.patch(
            "test_mock_services.get_worldclockap_time",
            return_value=mock_response
        )

        world_clock_response = get_worldclockap_time()

        what_is_today_response = requests.post(
            "http://127.0.0.1:16002/what_is_today",
            json={"currentDateTime": world_clock_response.currentDateTime}
        )

        assert what_is_today_response.status_code == 200, "Сервис недоступен"
        what_is_today_data = WhatIsTodayResponse(**what_is_today_response.json())
        assert what_is_today_data.message == "Новый год", "ДОЛЖЕН БЫТЬ НОВЫЙ ГОД!"

    def test_what_is_today_by_stub(self, monkeypatch):
        """Тест с использованием Stub - проверка 9 мая"""
        monkeypatch.setattr("test_mock_services.get_worldclockap_time", stub_get_worldclockap_time)

        world_clock_response = get_worldclockap_time()

        what_is_today_response = requests.post(
            "http://127.0.0.1:16002/what_is_today",
            json={"currentDateTime": world_clock_response.currentDateTime}
        )

        assert what_is_today_response.status_code == 200, "Сервис недоступен"
        what_is_today_data = WhatIsTodayResponse(**what_is_today_response.json())
        assert what_is_today_data.message == "День Победы", "ДОЛЖЕН БЫТЬ ДЕНЬ ПОБЕДЫ!"

    def run_wiremock_worldclockap_time(self):
        """Настройка WireMock для эмуляции worldclockapi"""
        wiremock_url = "http://localhost:8080/__admin/mappings"
        mapping = {
            "request": {
                "method": "GET",
                "url": "/wire/mock/api/json/utc/now"
            },
            "response": {
                "status": 200,
                "body": '''{
                    "$id": "1",
                    "currentDateTime": "2025-03-08T00:00Z",
                    "utcOffset": "00:00",
                    "isDayLightSavingsTime": false,
                    "dayOfTheWeek": "Wednesday",
                    "timeZoneName": "UTC",
                    "currentFileTime": 1324567890123,
                    "ordinalDate": "2025-1",
                    "serviceResponse": null
                }'''
            }
        }
        response = requests.post(wiremock_url, json=mapping)
        assert response.status_code == 201, "Не удалось настроить WireMock"

    def test_what_is_today_by_wiremock(self):
        """Тест с WireMock - проверка 8 марта"""
        self.run_wiremock_worldclockap_time()

        world_clock_response = requests.get("http://localhost:8080/wire/mock/api/json/utc/now")
        assert world_clock_response.status_code == 200, "WireMock недоступен"

        current_date_time = WorldClockResponse(**world_clock_response.json()).currentDateTime

        what_is_today_response = requests.post(
            "http://127.0.0.1:16002/what_is_today",
            json={"currentDateTime": current_date_time}
        )

        assert what_is_today_response.status_code == 200, f"Сервис вернул {what_is_today_response.status_code}"
        response_data = what_is_today_response.json()
        assert response_data["message"] == "Международный женский день"

    def test_fake_worldclockap(self):
        """проверка работоспособности сервиса worldclockap"""
        world_clock_response = get_fake_worldclockap_time()
        current_date_time = world_clock_response.currentDateTime
        print(f"Текущая дата и время: {current_date_time=}")
        assert current_date_time == datetime.datetime.now(pytz.utc).strftime("%Y-%m-%dT%H:%MZ"), "Дата не совпадает"

    def test_fake_what_is_today(self):
        """проверка работоспособности Fake сервиса what_is_today"""
        world_clock_response = get_fake_worldclockap_time()

        what_is_today_response = requests.post(
            "http://127.0.0.1:16002/what_is_today",
            json={"currentDateTime": world_clock_response.currentDateTime}
        )

        assert what_is_today_response.status_code == 200, "Удаленный сервис недоступен"
        what_is_today_data = WhatIsTodayResponse(**what_is_today_response.json())
        assert what_is_today_data.message == "Сегодня нет праздников в России.", "Сегодня нет праздника!"