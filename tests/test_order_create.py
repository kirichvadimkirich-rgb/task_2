from config.settings import BASE_URL, API_DOCS_URL
from data.static_data import ERROR_MESSAGES
from utils.allure_helpers import attach_response
import allure


@allure.feature('Создание заказа')
@allure.link(BASE_URL, name='Ссылка на сайт')
@allure.link(API_DOCS_URL, name='Ссылка на документацию API')
class TestOrderCreate:
    @allure.title('Создание заказа с авторизацией и валидными ингредиентами')
    def test_create_order_with_auth_and_ingredients(self,  order_client, create_user_response, real_ingredient_id):
        _, _, token = create_user_response
        ingredients = [real_ingredient_id]

        with allure.step('Отправить POST-запрос на создание заказа (с токеном)'):
            resp = order_client.create_order(ingredients, token=token)
            attach_response(resp, name_prefix="Создание заказа (авторизован)")

        with allure.step('Проверить код ответа: 200'):
            assert resp.status_code == 200

        with allure.step('Проверить success и поле order'):
            json_body = resp.json()
            assert json_body['success'] is True
            assert 'order' in json_body


    @allure.title('Создание заказа без авторизации, но с валидными ингредиентами')
    def test_create_order_without_auth_with_ingredients(self, order_client, real_ingredient_id):
        ingredients = [real_ingredient_id]

        with allure.step('Отправить POST-запрос на создание заказа (без токена)'):
            resp = order_client.create_order(ingredients, token=None)
            attach_response(resp, name_prefix="Создание заказа (без авторизации)")

        with allure.step('Проверить код ответа: 200 (заказ может быть создан и для гостя)'):
            assert resp.status_code == 200

        with allure.step('Проверить тело ответа: success: true, name, order'):
            json_body = resp.json()
            assert json_body['success'] is True
            assert 'name' in json_body
            assert 'number' in json_body['order']
            assert json_body['order']['number'] is not None
  

    @allure.title('Создание заказа с авторизацией, но без ингредиентов (ошибка)')
    def test_create_order_no_ingredients(self, order_client, create_user_response):
        _, _, token = create_user_response
        ingredients = []

        with allure.step('Отправить POST-запрос без ингредиентов'):
            resp = order_client.create_order(ingredients, token=token)
            attach_response(resp, name_prefix="Заказ без ингредиентов")

        with allure.step('Проверить код ответа: 400'):
            assert resp.status_code == 400

        with allure.step(f'Проверить сообщение: "{ERROR_MESSAGES["missing_ingredients"]}"'):
            assert resp.json()['message'] == ERROR_MESSAGES["missing_ingredients"]


    @allure.title('Создание заказа с авторизацией и неверным хешем ингредиента')
    def test_create_order_invalid_ingredient_hash(self, order_client, create_user_response):
        _, _, token = create_user_response
        invalid_ingredients = ["invalid_hash_12345"]

        with allure.step('Отправить POST-запрос с несуществующим ID ингредиента'):
            resp = order_client.create_order(invalid_ingredients, token=token)
            attach_response(resp, name_prefix="Неверный хеш ингредиента")

        with allure.step('Проверить код ответа: 500'):
            assert resp.status_code ==500

        with allure.step('Проверить, что ответ содержит "Internal Server Error"'):
            assert "Internal Server Error" in resp.text