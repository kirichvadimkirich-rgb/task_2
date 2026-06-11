from api_clients.base_client import BaseClient
from config.endpoints import REGISTER_USER, LOGIN_USER, USER_INFO, DELETE_USER

class UserClient(BaseClient):
    def register(self, user_data):
        return self.post(REGISTER_USER, json=user_data)

    def login(self, email, password):
        return self.post(LOGIN_USER, json={"email": email, "password": password})

    def get_user(self, token):
        headers = {"Authorization": token}
        return self.get(USER_INFO, headers=headers)

    def update_user(self, token, update_data):
        headers = {"Authorization": token}
        return self.patch(USER_INFO, json=update_data, headers=headers)

    def delete_user(self, token):
        headers = {"Authorization": token}
        return self.delete(DELETE_USER, headers=headers)