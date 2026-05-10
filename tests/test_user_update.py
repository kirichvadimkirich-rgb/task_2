from config.settings import BASE_URL, API_DOCS_URL
from data.generator import generate_random_string
from utils.allure_helpers import attach_response
from data.static_data import ERROR_MESSAGES
import allure


@allure.feature('Изменение данных пользователя')
@allure.link(BASE_URL, name='Ссылка на сайт')
@allure.link(API_DOCS_URL, name='Ссылка на документацию API')
class TestUserUpdate:
    @allure.title('Изменение данных пользователя с авторизацией')
    def test_update_user_authorized_success(self, user_client, create_user_response):
        _, _, token = create_user_response
        assert token, "Токен не получен"

        new_email = f"updated_{generate_random_string(6)}@test.com"
        new_name = f"Updated_{generate_random_string(5)}"
        update_data = {"email": new_email, "name": new_name}

        with allure.step('Отправить PATCH-запрос на изменение данных (с токеном)'):
            resp = user_client.update_user(token, update_data)
            attach_response(resp, name_prefix="Изменение данных")

        with allure.step('Проверить код ответа: 200'):
            assert resp.status_code == 200

        with allure.step('Проверить, что данные обновились'):
            json_body = resp.json()
            assert json_body['success'] is True
            assert json_body['user']['email'] == new_email
            assert json_body['user']['name'] == new_name


    @allure.title('Изменение данных пользователя без авторизации (ожидается ошибка)')
    def test_update_user_unauthorized_fails(self, user_client):
        new_data = {"email": "unauth@test.com", "name": "NoToken"}

        with allure.step('Отправить PATCH-запрос без Authorization'):
            resp = user_client.update_user(token=None, update_data=new_data)
            attach_response(resp, name_prefix="Изменение без авторизации")

        with allure.step('Проверить код ответа: 401'):
            assert resp.status_code == 401

        with allure.step(f'Проверить сообщение об ошибке: "{ERROR_MESSAGES["unauthorized"]}"'):
            assert resp.json()['message'] == ERROR_MESSAGES["unauthorized"]