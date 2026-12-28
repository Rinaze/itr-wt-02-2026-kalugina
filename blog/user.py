import hashlib
import hmac
import os
from dataclasses import dataclass, field

from blog.person.name import Name
from blog.uuid import UUID

SCRYPT_N = 2**14
SCRYPT_R = 8
SCRYPT_P = 1


@dataclass(frozen=True)
class User:
    uuid: UUID
    username: str
    hashed_password: str = field(repr=False)
    name: Name

    @staticmethod
    def _hash(password: str) -> str:
        # Соль случайная для каждого пользователя, параметры scrypt
        # хранятся в самой строке хеша: scrypt$n$r$p$<соль>$<хеш>.
        salt = os.urandom(16)
        hashed = hashlib.scrypt(password.encode(), salt=salt, n=SCRYPT_N, r=SCRYPT_R, p=SCRYPT_P)
        return f"scrypt${SCRYPT_N}${SCRYPT_R}${SCRYPT_P}${salt.hex()}${hashed.hex()}"

    @staticmethod
    def _hash_legacy(password: str, uuid: UUID) -> str:
        # Старый формат sha256 с солью-UUID (уроки до 9).
        return hashlib.sha256(f"{uuid}{password}".encode()).hexdigest()

    @classmethod
    def create_from(cls, username: str, password: str, name: Name) -> "User":
        uuid = UUID.random()
        return cls(uuid, username, cls._hash(password), name)

    def check_password(self, password: str) -> bool:
        if "$" not in self.hashed_password:
            # Хеш старого формата sha256: такие пользователи могут войти,
            # но при пересохранении получат scrypt.
            return hmac.compare_digest(self.hashed_password, self._hash_legacy(password, self.uuid))

        try:
            algo, n, r, p, salt_hex, hash_hex = self.hashed_password.split("$")
            if algo != "scrypt":
                return False
            computed = hashlib.scrypt(
                password.encode(),
                salt=bytes.fromhex(salt_hex),
                n=int(n),
                r=int(r),
                p=int(p),
            )
        except (ValueError, TypeError):
            return False

        return hmac.compare_digest(computed.hex(), hash_hex)

    def __str__(self) -> str:
        return f"Пользователь {self.username}: {self.name}"
