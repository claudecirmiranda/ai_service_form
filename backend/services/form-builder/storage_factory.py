"""
Storage Factory & Configuration
Gerencia instanciação de backends de storage via env vars
"""

from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
import os

from storage_abstraction import (
    StorageBackend,
    MinIOStorageBackend,
    OCIStorageBackend,
)
import io
from pathlib import Path
from datetime import datetime, timedelta


# ===== CONFIGURATION =====

class StorageSettings(BaseSettings):
    """
    Configurações de storage vindas de variáveis de ambiente
    """
    model_config = SettingsConfigDict(extra="ignore", env_file=".env")

    # Storage Type
    storage_type: str = "minio"  # minio, oci, local

    # MinIO Settings
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_bucket_name: str = "ticket-attachments"
    minio_secure: bool = False

    # OCI Settings
    oci_config_file: Optional[str] = None  # Path to OCI config file
    oci_namespace: Optional[str] = None
    oci_bucket_name: Optional[str] = None
    oci_region: Optional[str] = None

    # Local Storage Settings
    local_storage_path: str = "./local_storage"

    # General Settings
    max_file_size_mb: int = 50
    allowed_mime_types: str = (
        "image/jpeg,image/png,image/gif,image/webp,image/svg+xml,"
        "application/pdf,application/msword,"
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document,"
        "application/vnd.ms-excel,"
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,"
        "text/plain,text/csv,application/json,"
        "application/zip,application/x-rar-compressed"
    )

    # Campos extras opcionais (se realmente usados em StorageSettings)
    anthropic_api_key: Optional[str] = None
    groq_api_key: Optional[str] = None

    #class Config:
    #    env_file = ".env"
    #    env_file_encoding = "utf-8"
    #    case_sensitive = False

    @property
    def max_file_size_bytes(self) -> int:
        """Converte MB para bytes"""
        return self.max_file_size_mb * 1024 * 1024

    @property
    def allowed_mime_types_list(self) -> list[str]:
        """Retorna lista de tipos MIME permitidos"""
        return [mime.strip() for mime in self.allowed_mime_types.split(",")]


@lru_cache()
def get_storage_settings() -> StorageSettings:
    """Singleton para settings"""
    return StorageSettings()


# ===== LOCAL STORAGE BACKEND =====

from storage_abstraction import StorageFile, StorageBackend


class LocalStorageBackend(StorageBackend):
    """Implementação simples para armazenamento local"""

    def __init__(self, base_path: str = "./local_storage"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    async def upload_file(
        self,
        file: io.BytesIO,
        destination_path: str,
        mime_type: str,
        metadata: Optional[dict] = None
    ) -> StorageFile:
        dest = self.base_path / destination_path
        dest.parent.mkdir(parents=True, exist_ok=True)

        file.seek(0)
        with open(dest, "wb") as f:
            f.write(file.read())

        file_size = dest.stat().st_size
        checksum_md5 = self.calculate_md5(open(dest, "rb"))

        return StorageFile(
            file_path=str(dest),
            file_size=file_size,
            mime_type=mime_type,
            checksum_md5=checksum_md5,
            storage_url=str(dest.absolute()),
            metadata=metadata,
        )

    async def download_file(self, file_path: str) -> io.BytesIO:
        full_path = self.base_path / file_path
        with open(full_path, "rb") as f:
            return io.BytesIO(f.read())

    async def delete_file(self, file_path: str) -> bool:
        full_path = self.base_path / file_path
        if full_path.exists():
            full_path.unlink()
            return True
        return False

    async def file_exists(self, file_path: str) -> bool:
        return (self.base_path / file_path).exists()

    async def get_file_url(self, file_path: str, expires_in: int = 3600) -> str:
        """Local não gera URL assinada, retorna caminho absoluto"""
        return str((self.base_path / file_path).absolute())

    async def get_file_metadata(self, file_path: str) -> dict:
        full_path = self.base_path / file_path
        if not full_path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")

        stat = full_path.stat()
        return {
            "size": stat.st_size,
            "last_modified": datetime.fromtimestamp(stat.st_mtime),
            "content_type": None,  # poderia ser inferido pelo mimetypes
            "metadata": {},
        }


# ===== STORAGE FACTORY =====

class StorageFactory:
    """
    Factory para criar instâncias de storage backends
    baseado em configuração
    """

    _instance: Optional[StorageBackend] = None

    @classmethod
    def get_storage(cls, settings: Optional[StorageSettings] = None) -> StorageBackend:
        """
        Retorna instância singleton do storage backend configurado

        Args:
            settings: Configurações (opcional, usa get_storage_settings() se None)

        Returns:
            Instância do storage backend
        """
        if cls._instance is not None:
            return cls._instance

        if settings is None:
            settings = get_storage_settings()

        storage_type = settings.storage_type.lower()

        if storage_type == "minio":
            cls._instance = cls._create_minio_storage(settings)
        elif storage_type == "oci":
            cls._instance = cls._create_oci_storage(settings)
        elif storage_type == "local":
            cls._instance = cls._create_local_storage(settings)
        else:
            raise ValueError(f"Storage type não suportado: {storage_type}")

        return cls._instance

    @classmethod
    def _create_minio_storage(cls, settings: StorageSettings) -> MinIOStorageBackend:
        """Cria instância MinIO"""
        return MinIOStorageBackend(
            endpoint=settings.minio_endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            bucket_name=settings.minio_bucket_name,
            secure=settings.minio_secure,
        )

    @classmethod
    def _create_oci_storage(cls, settings: StorageSettings) -> OCIStorageBackend:
        """Cria instância OCI"""
        config = None
        if settings.oci_config_file:
            import oci
            config = oci.config.from_file(settings.oci_config_file)

        return OCIStorageBackend(
            config=config,
            namespace=settings.oci_namespace,
            bucket_name=settings.oci_bucket_name,
        )

    @classmethod
    def _create_local_storage(cls, settings: StorageSettings) -> LocalStorageBackend:
        """Cria instância Local"""
        return LocalStorageBackend(base_path=settings.local_storage_path)
