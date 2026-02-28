import json
import requests
import logging
import os
from pydantic import BaseModel
from constants import RED, GREEN, RESET


class CustomRequester:
    """
    Кастомный реквестер для стандартизации и упрощения отправки HTTP-запросов.
    """
    base_headers = {
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    def __init__(self, session, base_url):
        self.session = session
        self.base_url = base_url
        self.session.headers = self.base_headers.copy()
        self.headers = self.session.headers
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.INFO)

    def send_request(self, method, endpoint, data=None, params=None, expected_status=200, need_logging=True):

        url = f"{self.base_url}{endpoint}"

        if isinstance(data, BaseModel):
            data = json.loads(data.model_dump_json(exclude_unset=True))

        response = self.session.request(method, url, json=data, params=params, headers=self.session.headers)

        if need_logging:
            self.log_request_and_response(response)


        if expected_status is not None:
            if isinstance(expected_status, (list, tuple)):
                if response.status_code not in expected_status:
                    raise ValueError(
                        f"Unexpected status code: {response.status_code}. Expected one of: {expected_status}")
            elif response.status_code != expected_status:
                raise ValueError(f"Unexpected status code: {response.status_code}. Expected: {expected_status}")
        # Если expected_status is None - пропускаем проверку полностью

        return response

    def log_request_and_response(self, response):
        """
        Логгирование запросов и ответов. Настройки логгирования описаны в pytest.ini
        Преобразует вывод в curl-like (-H хэдэеры), (-d тело)

        :param response: Объект response получаемый из метода "send_request"
        """
        try:
            request = response.request
            headers = " \\\n".join([f"-H '{header}: {value}'" for header, value in request.headers.items()])
            full_test_name = f"pytest {os.environ.get('PYTEST_CURRENT_TEST', '').replace(' (call)', '')}"

            # Формируем тело запроса для curl
            body = ""
            if hasattr(request, 'body') and request.body is not None:
                if isinstance(request.body, bytes):
                    body = request.body.decode('utf-8')
                elif isinstance(request.body, str):
                    body = request.body
                body = f"-d '{body}'" if body and body != '{}' else ''

            # Логируем запрос
            self.logger.info(
                f"\n{'=' * 40} REQUEST {'=' * 40}\n"
                f"{GREEN}{full_test_name}{RESET}\n"
                f"curl -X {request.method} '{request.url}' \\\n"
                f"{headers} \\\n"
                f"{body}"
            )

            # Логируем ответ
            response_status = response.status_code
            is_success = response.ok
            response_data = response.text

            # Пытаемся красиво отформатировать JSON
            try:
                response_data = json.dumps(response.json(), indent=2, ensure_ascii=False)
            except:
                pass

            self.logger.info(f"\n{'=' * 40} RESPONSE {'=' * 40}")
            if not is_success:
                self.logger.info(
                    f"STATUS_CODE: {RED}{response_status}{RESET}\n"
                    f"DATA: {RED}{response_data}{RESET}"
                )
            else:
                self.logger.info(
                    f"STATUS_CODE: {GREEN}{response_status}{RESET}\n"
                    f"DATA:\n{GREEN}{response_data}{RESET}"
                )
            self.logger.info(f"{'=' * 80}\n")

        except Exception as e:
            self.logger.error(f"\nLogging went wrong: {type(e)} - {e}")

    def _update_session_headers(self, **kwargs):
        """
        Обновление заголовков сессии.
        :param kwargs: Дополнительные заголовки.
        """
        self.session.headers.update(kwargs)
        if hasattr(self, 'headers'):
            self.headers.update(kwargs)
