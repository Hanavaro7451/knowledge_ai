from pwdlib import PasswordHash


class Hasher:

    def __init__(self) -> None:
        self.hasher = PasswordHash.recommended()

    def hash_password(self, password) -> str:
        return self.hasher.hash(password)

    def verify_password(self, password_in, password_hash) -> bool:
        return self.hasher.verify(password_in, password_hash)
