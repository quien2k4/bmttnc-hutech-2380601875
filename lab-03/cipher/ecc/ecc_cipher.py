from pathlib import Path
from threading import Lock

from ecdsa import BadSignatureError, SigningKey, VerifyingKey


class ECCCipher:
    def __init__(self, keys_dir=None):
        self.keys_dir = Path(keys_dir) if keys_dir is not None else Path(__file__).parent / "keys"
        self.private_key_path = self.keys_dir / "privateKey.pem"
        self.public_key_path = self.keys_dir / "publicKey.pem"
        self._key_lock = Lock()

    def generate_keys(self):
        private_key = SigningKey.generate()
        public_key = private_key.get_verifying_key()

        with self._key_lock:
            self.keys_dir.mkdir(parents=True, exist_ok=True)
            self.private_key_path.write_bytes(private_key.to_pem())
            self.public_key_path.write_bytes(public_key.to_pem())

    def load_keys(self):
        with self._key_lock:
            private_key = SigningKey.from_pem(self.private_key_path.read_bytes())
            public_key = VerifyingKey.from_pem(self.public_key_path.read_bytes())

        if private_key.get_verifying_key() != public_key:
            raise ValueError("ECC keys do not match")

        return private_key, public_key

    def sign(self, message, key):
        return key.sign_deterministic(message.encode("utf-8"))

    def verify(self, message, signature, key):
        try:
            return key.verify(signature, message.encode("utf-8"))
        except BadSignatureError:
            return False
