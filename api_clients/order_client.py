from api_clients.base_client import BaseClient
from config.endpoints import CREATE_ORDER, GET_USER_ORDERS

class OrderClient(BaseClient):
    def create_order(self, ingredients, token=None):
        #Создание заказа. ingredients: список id ингредиентов.
        json_data = {"ingredients": ingredients}
        headers = {"Authorization": token} if token else None
        return self.post(CREATE_ORDER, json=json_data, headers=headers)

    def get_user_orders(self, token):
        headers = {"Authorization": token}
        return self.get(GET_USER_ORDERS, headers=headers)