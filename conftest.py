import pytest
import allure
from api_clients.user_client import UserClient
from api_clients.ingredients_client import IngredientsClient
from api_clients.order_client import OrderClient
from data.generator import generate_user_data
from utils.allure_helpers import attach_request_data, attach_response


@pytest.fixture
def user_client():
    return UserClient()


@pytest.fixture
def ingredients_client():
    return IngredientsClient()

@pytest.fixture
def order_client():
    return OrderClient()


@pytest.fixture
def real_ingredient_id(ingredients_client):
    #Возвращает реальный ID ингредиента для тестов заказа.
    with allure.step('Получить список ингредиентов и взять первый ID'):
        resp = ingredients_client.get_ingredients()
        attach_response(resp, name_prefix="Список ингредиентов")
        ingredients = resp.json()['data']
        ingredient_id = ingredients[0]['_id']
        allure.attach(str(ingredient_id), name="Выбранный ID ингредиента", attachment_type=allure.attachment_type.TEXT)
        return ingredient_id


@pytest.fixture
def create_user_response(user_client):
    #Фикстура создаёт пользователя, возвращает (response, data, token) и удаляет пользователя после теста.
    with allure.step('Сгенерировать данные для нового пользователя'):
        data = generate_user_data()
        attach_request_data(data, name='Данные пользователя')

    with allure.step('Отправить POST-запрос на создание пользователя'):
        response = user_client.register(data)
        attach_response(response, name_prefix="Создание пользователя")

    token = None
    if response.status_code == 200:
        token = response.json().get('accessToken')

    yield response, data, token

    # Teardown: удаляем пользователя, если он создан и есть токен
    if token:
        with allure.step('Удалить созданного пользователя'):
            delete_resp = user_client.delete_user(token)
            attach_response(delete_resp, name_prefix="Удаление пользователя")


@pytest.fixture
def delete_user_on_teardown(user_client):
    """Фикстура, которая удаляет пользователя по токену после теста."""
    tokens = []
    def register_token(token):
        tokens.append(token)
    yield register_token
    for token in tokens:
        if token:
            with allure.step('Удалить пользователя (teardown)'):
                user_client.delete_user(token)