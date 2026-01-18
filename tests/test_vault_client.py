import pytest
from unittest.mock import Mock, patch, MagicMock

from src.vault.client import VaultClient
from src.utils.exceptions import VaultError


class TestVaultClient:
    @pytest.fixture
    def mock_hvac_client(self):
        with patch("hvac.Client") as mock:
            client = MagicMock()
            client.is_authenticated.return_value = True
            mock.return_value = client
            yield client

    @pytest.fixture
    def vault_client(self, mock_hvac_client):
        with patch.dict("os.environ", {"VAULT_TOKEN": "test-token"}):
            return VaultClient()

    def test_client_initialization(self, vault_client, mock_hvac_client):
        assert vault_client.url == "http://localhost:8200"
        assert vault_client.token == "test-token"
        mock_hvac_client.is_authenticated.assert_called_once()

    def test_client_initialization_no_token(self):
        with patch.dict("os.environ", {}, clear=True):
            with pytest.raises(VaultError, match="Vault token not provided"):
                VaultClient()

    def test_read_secret(self, vault_client, mock_hvac_client):
        mock_hvac_client.secrets.kv.v2.read_secret_version.return_value = {
            "data": {"data": {"password": "secret123"}}
        }

        result = vault_client.read_secret("app/db")

        assert result == {"password": "secret123"}
        mock_hvac_client.secrets.kv.v2.read_secret_version.assert_called_once()

    def test_write_secret(self, vault_client, mock_hvac_client):
        data = {"password": "newsecret"}

        vault_client.write_secret("app/db", data)

        mock_hvac_client.secrets.kv.v2.create_or_update_secret.assert_called_once_with(
            path="app/db",
            secret=data,
            mount_point="secret",
        )

    def test_delete_secret(self, vault_client, mock_hvac_client):
        vault_client.delete_secret("app/db")

        mock_hvac_client.secrets.kv.v2.delete_metadata_and_all_versions.assert_called_once()

    def test_list_secrets(self, vault_client, mock_hvac_client):
        mock_hvac_client.secrets.kv.v2.list_secrets.return_value = {
            "data": {"keys": ["secret1", "secret2"]}
        }

        result = vault_client.list_secrets("app/")

        assert result == ["secret1", "secret2"]

    def test_encrypt(self, vault_client, mock_hvac_client):
        mock_hvac_client.secrets.transit.encrypt_data.return_value = {
            "data": {"ciphertext": "vault:v1:encrypted"}
        }

        result = vault_client.encrypt("plaintext")

        assert result == "vault:v1:encrypted"

    def test_decrypt(self, vault_client, mock_hvac_client):
        mock_hvac_client.secrets.transit.decrypt_data.return_value = {
            "data": {"plaintext": "decrypted"}
        }

        result = vault_client.decrypt("vault:v1:encrypted")

        assert result == "decrypted"

    def test_get_database_credentials(self, vault_client, mock_hvac_client):
        mock_hvac_client.secrets.database.generate_credentials.return_value = {
            "data": {
                "username": "v-root-app-12345",
                "password": "A1a-random-password",
            }
        }

        result = vault_client.get_database_credentials("app-role")

        assert result["username"] == "v-root-app-12345"
        assert result["password"] == "A1a-random-password"

    def test_renew_token(self, vault_client, mock_hvac_client):
        vault_client.renew_token()

        mock_hvac_client.auth.token.renew_self.assert_called_once()

    def test_is_sealed(self, vault_client, mock_hvac_client):
        mock_hvac_client.sys.is_sealed.return_value = False

        result = vault_client.is_sealed()

        assert result is False
