import os
from typing import Dict, Optional, Any

import hvac
from hvac.exceptions import VaultError as HvacVaultError

from ..utils.logger import get_logger
from ..utils.exceptions import VaultError

logger = get_logger(__name__)


class VaultClient:
    def __init__(
        self,
        url: Optional[str] = None,
        token: Optional[str] = None,
        namespace: Optional[str] = None,
    ):
        self.url = url or os.getenv("VAULT_ADDR", "http://localhost:8200")
        self.token = token or os.getenv("VAULT_TOKEN")
        self.namespace = namespace or os.getenv("VAULT_NAMESPACE")

        if not self.token:
            raise VaultError("Vault token not provided")

        self.client = hvac.Client(
            url=self.url,
            token=self.token,
            namespace=self.namespace,
        )

        if not self.client.is_authenticated():
            raise VaultError("Failed to authenticate with Vault")

        logger.info(f"Connected to Vault at {self.url}")

    def read_secret(self, path: str, mount_point: str = "secret") -> Dict[str, Any]:
        try:
            response = self.client.secrets.kv.v2.read_secret_version(
                path=path,
                mount_point=mount_point,
            )
            return response["data"]["data"]
        except HvacVaultError as e:
            raise VaultError(f"Failed to read secret at {path}: {e}")

    def write_secret(
        self, path: str, data: Dict[str, Any], mount_point: str = "secret"
    ) -> None:
        try:
            self.client.secrets.kv.v2.create_or_update_secret(
                path=path,
                secret=data,
                mount_point=mount_point,
            )
            logger.info(f"Secret written to {path}")
        except HvacVaultError as e:
            raise VaultError(f"Failed to write secret to {path}: {e}")

    def delete_secret(self, path: str, mount_point: str = "secret") -> None:
        try:
            self.client.secrets.kv.v2.delete_metadata_and_all_versions(
                path=path,
                mount_point=mount_point,
            )
            logger.info(f"Secret deleted from {path}")
        except HvacVaultError as e:
            raise VaultError(f"Failed to delete secret at {path}: {e}")

    def list_secrets(self, path: str = "", mount_point: str = "secret") -> list:
        try:
            response = self.client.secrets.kv.v2.list_secrets(
                path=path,
                mount_point=mount_point,
            )
            return response["data"]["keys"]
        except HvacVaultError as e:
            raise VaultError(f"Failed to list secrets at {path}: {e}")

    def encrypt(self, plaintext: str, key_name: str = "app-key") -> str:
        try:
            response = self.client.secrets.transit.encrypt_data(
                name=key_name,
                plaintext=plaintext,
            )
            return response["data"]["ciphertext"]
        except HvacVaultError as e:
            raise VaultError(f"Failed to encrypt data: {e}")

    def decrypt(self, ciphertext: str, key_name: str = "app-key") -> str:
        try:
            response = self.client.secrets.transit.decrypt_data(
                name=key_name,
                ciphertext=ciphertext,
            )
            return response["data"]["plaintext"]
        except HvacVaultError as e:
            raise VaultError(f"Failed to decrypt data: {e}")

    def get_database_credentials(self, role: str) -> Dict[str, str]:
        try:
            response = self.client.secrets.database.generate_credentials(
                name=role,
            )
            return {
                "username": response["data"]["username"],
                "password": response["data"]["password"],
            }
        except HvacVaultError as e:
            raise VaultError(f"Failed to get database credentials: {e}")

    def renew_token(self) -> None:
        try:
            self.client.auth.token.renew_self()
            logger.info("Token renewed successfully")
        except HvacVaultError as e:
            raise VaultError(f"Failed to renew token: {e}")

    def is_sealed(self) -> bool:
        try:
            return self.client.sys.is_sealed()
        except HvacVaultError as e:
            raise VaultError(f"Failed to check seal status: {e}")
