# Сообщения об ошибках (из документации API)
ERROR_MESSAGES = {
    "user_exists": "User already exists",
    "missing_fields": "Email, password and name are required fields",
    "invalid_credentials": "email or password are incorrect",
    "missing_ingredients": "Ingredient ids must be provided",
    "unauthorized": "You should be authorised",
}

# Обязательные поля для создания пользователя
REQUIRED_USER_FIELDS = ["email", "password", "name"]

# Неверные комбинации для логина
INVALID_LOGIN_COMBINATIONS = [
    ("wrong@test.com", "valid_password_placeholder"),  # неверный email
    ("valid_email_placeholder", "wrongpassword"),         # неверный пароль
    ("wrong@test.com", "wrongpassword")                # оба неверны
]
