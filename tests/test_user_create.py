from config.settings import BASE_URL, API_DOCS_URL
from data.generator import generate_user_data
from utils.allure_helpers import attach_response, attach_request_data
from data.static_data import ERROR_MESSAGES, REQUIRED_USER_FIELDS
import allure
import pytest

@allure.feature('Создание пользователя')
@allure.link(BASE_URL, name='Ссылка на сайт')
@allure.link(API_DOCS_URL, name='Ссылка на документацию API')
class TestUserCreate:
    @allure.title('Успешное создание уникального пользователя')
    def test_create_unique_user_success(self, user_client):
        with allure.step('Сгенерировать данные нового пользователя'):
            data = generate_user_data()
            attach_request_data(data, name='Данные пользователя')

        with allure.step('Отправить POST-запрос на регистрацию'):
            response = user_client.register(data)
            attach_response(response, name_prefix="Регистрация")

        with allure.step('Проверить код ответа: 200'):
            assert response.status_code == 200

        with allure.step('Проверить тело ответа: success: true, user, accessToken, refreshToken'):
            json_body = response.json()
            assert json_body['success'] is True
            assert 'user' in json_body
            assert 'accessToken' in json_body
            assert 'refreshToken' in json_body

        with allure.step('Удалить созданного пользователя через токен'):
            token = json_body.get('accessToken')
            if token:
                delete_resp = user_client.delete_user(token)
                attach_response(delete_resp, name_prefix="Удаление пользователя")
      

    @allure.title('Создание пользователя, который уже зарегистрирован')
    def test_create_duplicate_user_fails(self, user_client, create_user_response):
        response_created, data, _ = create_user_response
        assert response_created.status_code == 200, "Предусловие: пользователь не создан"

        with allure.step('Повторить запрос с теми же данными'):
            duplicate_response = user_client.register(data)
            attach_response(duplicate_response, name_prefix="Повторная регистрация")

        with allure.step('Проверить код ответа: 403 '):
            assert duplicate_response.status_code == 403
            
        with allure.step(f'Проверить сообщение об ошибке: "{ERROR_MESSAGES["user_exists"]}"'):
            assert duplicate_response.json()['message'] == ERROR_MESSAGES["user_exists"]

    @allure.title('Создание пользователя без обязательного поля')
    @pytest.mark.parametrize("missing_field", REQUIRED_USER_FIELDS)
    def test_create_user_missing_field(self, user_client, missing_field):
        with allure.step('Сгенерировать данные пользователя'):
            data = generate_user_data()
            attach_request_data(data, name='Полные данные')

        with allure.step(f'Удалить поле "{missing_field}"'):
            del data[missing_field]
            attach_request_data(data, name='Данные без поля')

        with allure.step('Отправить POST-запрос на регистрацию'):
            response = user_client.register(data)
            attach_response(response, name_prefix="Регистрация")

        with allure.step('Проверить код ответа: 403'):
            assert response.status_code == 403
        with allure.step(f'Проверить сообщение: "{ERROR_MESSAGES["missing_fields"]}"'):
            assert response.json()['message'] == ERROR_MESSAGES["missing_fields"]