from config.settings import BASE_URL, API_DOCS_URL
from utils.allure_helpers import attach_response
from data.static_data import ERROR_MESSAGES
import allure

@allure.feature('Получение заказов конкретного пользователя')
@allure.link(BASE_URL, name='Ссылка на сайт')
@allure.link(API_DOCS_URL, name='Ссылка на документацию API')
class TestOrderListUser:
    @allure.title('Получение заказов авторизованного пользователя')
    def test_get_orders_authorized_success(self, order_client, create_user_response, real_ingredient_id):
        _, _, token = create_user_response
        with allure.step('Создать заказ'):
            ingredients = [real_ingredient_id]
            order_client.create_order(ingredients, token=token)

        with allure.step('Отправить GET-запрос на получение заказов пользователя'):
            resp = order_client.get_user_orders(token)
            attach_response(resp, name_prefix="Список заказов (авторизован)")

        with allure.step('Проверить код ответа: 200'):
            assert resp.status_code == 200

        with allure.step('Проверить структуру ответа: success, orders — список'):
            json_body = resp.json()
            assert json_body['success'] is True
            assert 'orders' in json_body
            assert isinstance(json_body['orders'], list)

    @allure.title('Получение заказов неавторизованного пользователя (ошибка)')
    def test_get_orders_unauthorized_fails(self, order_client):
        with allure.step('Отправить GET-запрос без токена'):
            resp = order_client.get_user_orders(token=None)
            attach_response(resp, name_prefix="Список заказов (без авторизации)")

        with allure.step('Проверить код ответа: 401'):
            assert resp.status_code == 401
            
        with allure.step(f'Проверить сообщение: "{ERROR_MESSAGES["unauthorized"]}"'):
            assert resp.json()['message'] == ERROR_MESSAGES["unauthorized"]