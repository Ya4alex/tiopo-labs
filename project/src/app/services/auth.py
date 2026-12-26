import psycopg

import security
from errors import ConflictError, UnauthorizedError


class AuthService:
    def __init__(self, uow):
        self._uow = uow

    def register(self, email, password, full_name, role,
                 birth_date=None, gender=None, company_name=None, city_id=None):
        try:
            user_id = self._uow.users.create(
                email, security.hash_password(password), full_name, role,
            )
            if role == "candidate":
                self._uow.candidates.create(
                    user_id, birth_date or "1990-01-01", gender or "male",
                )
            elif role == "employer":
                self._uow.employers.create(
                    user_id, company_name or full_name, city_id or 1,
                )
            self._uow.commit()
        except psycopg.errors.UniqueViolation:
            self._uow.rollback()
            raise ConflictError("Пользователь с таким email уже существует")

        return {"access_token": security.create_token(user_id, role), "role": role}

    def login(self, email, password):
        user = self._uow.users.find_by_email(email)
        if user is None or not security.verify_password(password, user["password_hash"]):
            raise UnauthorizedError("Неверный email или пароль")
        return {"access_token": security.create_token(user["id"], user["role"]),
                "role": user["role"]}
