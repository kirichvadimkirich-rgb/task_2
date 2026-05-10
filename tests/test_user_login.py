from config.settings import BASE_URL, API_DOCS_URL
from utils.allure_helpers import attach_response
from data.static_data import ERROR_MESSAGES, INVALID_LOGIN_COMBINATIONS
import allure
import pytest

@allure.feature('Логин пользователя')
@allure.link(BASE_URL, name='Ссылка на сайт')
@allure.link(API_DOCS_URL, name='Ссылка на документацию API')
class TestUserLogin:
    @allure.title('Успешный логин под существующим пользователем')
    def test_login_existing_user_success(self, user_client, create_user_response):
        _, data, _ = create_user_response

        with allure.step(f"Отправить POST-запрос на логин для пользователя {data['email']}"):
            login_resp = user_client.login(data['email'], data['password'])
            attach_response(login_resp, name_prefix="Логин")

        with allure.step('Проверить код ответа: 200'):
            assert login_resp.status_code == 200

        with allure.step('Проверить наличие accessToken и refreshToken, success: true'):
            json_body = login_resp.json()
            assert json_body['success'] is True
            assert 'accessToken' in json_body
            assert 'refreshToken' in json_body
            assert 'user' in json_body


    @allure.title('Логин с неверным логином или паролем')
    @pytest.mark.parametrize("email, password", INVALID_LOGIN_COMBINATIONS)
    def test_login_invalid_credentials(self, user_client, create_user_response, email, password):
        _, valid_data, _ = create_user_response
        valid_email = valid_data['email']
        valid_password = valid_data['password']

        # Замена плейсхолдеров на реальные валидные значения
        test_email = email.replace("valid_email_placeholder", valid_email)
        test_password = password.replace("valid_password_placeholder", valid_password)

        with allure.step(f'Отправить POST-запрос с email={test_email}, password={test_password}'):
            login_resp = user_client.login(test_email, test_password)
            attach_response(login_resp, name_prefix="Логин с неверными данными")

        with allure.step('Проверить код ответа: 401'):
            assert login_resp.status_code == 401

        with allure.step(f'Проверить сообщение: "{ERROR_MESSAGES["invalid_credentials"]}"'):
            assert login_resp.json()['message'] == ERROR_MESSAGES["invalid_credentials"]