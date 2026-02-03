"""
backend\services\form-builder\storage_abstraction.py
Storage Abstraction Layer
Interface comum para diferentes backends de storage (MinIO, OCI, Local)
"""

from abc import ABC, abstractmethod
from typing import BinaryIO, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
import os
import hashlib
import uuid
from pathlib import Path


@dataclass
class StorageFile:
    """Representa um arquivo no storage"""
    file_path: str
    file_size: int
    mime_type: str
    checksum_md5: str
    storage_url: Optional[str] = None
    metadata: Optional[dict] = None


class StorageBackend(ABC):
    """Interface abstrata para backends de storage"""

    @abstractmethod
    async def upload_file(
        self,
        file: BinaryIO,
        destination_path: str,
        mime_type: str,
        metadata: Optional[dict] = None
    ) -> StorageFile:
        """
        Upload de arquivo para o storage
        
        Args:
            file: Stream de bytes do arquivo
            destination_path: Caminho destino no storage
            mime_type: Tipo MIME do arquivo
            metadata: Metadados adicionais
            
        Returns:
            StorageFile com informações do arquivo armazenado
        """
        pass

    @abstractmethod
    async def download_file(
        self,
        file_path: str
    ) -> BinaryIO:
        """
        Download de arquivo do storage
        
        Args:
            file_path: Caminho do arquivo no storage
            
        Returns:
            Stream de bytes do arquivo
        """
        pass

    @abstractmethod
    async def delete_file(
        self,
        file_path: str
    ) -> bool:
        """
        Remove arquivo do storage
        
        Args:
            file_path: Caminho do arquivo no storage
            
        Returns:
            True se deletado com sucesso
        """
        pass

    @abstractmethod
    async def file_exists(
        self,
        file_path: str
    ) -> bool:
        """
        Verifica se arquivo existe
        
        Args:
            file_path: Caminho do arquivo
            
        Returns:
            True se arquivo existe
        """
        pass

    @abstractmethod
    async def get_file_url(
        self,
        file_path: str,
        expires_in: int = 3600
    ) -> str:
        """
        Gera URL assinada para acesso temporário
        
        Args:
            file_path: Caminho do arquivo
            expires_in: Tempo de expiração em segundos
            
        Returns:
            URL assinada para download
        """
        pass

    @abstractmethod
    async def get_file_metadata(
        self,
        file_path: str
    ) -> dict:
        """
        Obtém metadados do arquivo
        
        Args:
            file_path: Caminho do arquivo
            
        Returns:
            Dict com metadados
        """
        pass

    @staticmethod
    def generate_unique_filename(original_filename: str) -> str:
        """
        Gera nome único para arquivo mantendo extensão
        
        Args:
            original_filename: Nome original do arquivo
            
        Returns:
            Nome único gerado
        """
        ext = Path(original_filename).suffix
        unique_id = uuid.uuid4().hex
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        return f"{timestamp}_{unique_id}{ext}"

    @staticmethod
    def calculate_md5(file: BinaryIO) -> str:
        """
        Calcula hash MD5 do arquivo
        
        Args:
            file: Stream de bytes do arquivo
            
        Returns:
            Hash MD5 em hexadecimal
        """
        file.seek(0)
        md5_hash = hashlib.md5()
        for chunk in iter(lambda: file.read(8192), b""):
            md5_hash.update(chunk)
        file.seek(0)
        return md5_hash.hexdigest()

    @staticmethod
    def get_file_extension(filename: str) -> str:
        """Extrai extensão do arquivo"""
        return Path(filename).suffix.lower().lstrip('.')

    @staticmethod
    def build_storage_path(
        ticket_id: str,
        filename: str,
        base_path: str = "attachments"
    ) -> str:
        """
        Constrói caminho estruturado para o arquivo
        Format: attachments/TICKET_ID/FILENAME
        
        Args:
            ticket_id: ID do ticket
            filename: Nome do arquivo
            base_path: Diretório base
            
        Returns:
            Caminho completo estruturado
        """
        return f"{base_path}/{ticket_id}/{filename}"


# ===== MINIO IMPLEMENTATION =====

from minio import Minio
from minio.error import S3Error
import io


class MinIOStorageBackend(StorageBackend):
    """Implementação para MinIO (S3-compatible)"""

    def __init__(
        self,
        endpoint: str,
        access_key: str,
        secret_key: str,
        bucket_name: str,
        secure: bool = False
    ):
        self.client = Minio(
            endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=secure
        )
        self.bucket_name = bucket_name
        self._ensure_bucket_exists()

    def _ensure_bucket_exists(self):
        """Cria bucket se não existir"""
        try:
            if not self.client.bucket_exists(self.bucket_name):
                self.client.make_bucket(self.bucket_name)
        except S3Error as e:
            raise Exception(f"Erro ao verificar/criar bucket: {e}")

    async def upload_file(
        self,
        file: BinaryIO,
        destination_path: str,
        mime_type: str,
        metadata: Optional[dict] = None
    ) -> StorageFile:
        """Upload para MinIO"""
        try:
            # Calcula tamanho e MD5
            file.seek(0, os.SEEK_END)
            file_size = file.tell()
            file.seek(0)
            checksum_md5 = self.calculate_md5(file)

            # Upload
            self.client.put_object(
                self.bucket_name,
                destination_path,
                file,
                length=file_size,
                content_type=mime_type,
                metadata=metadata or {}
            )

            # Gera URL de acesso
            storage_url = await self.get_file_url(destination_path)

            return StorageFile(
                file_path=destination_path,
                file_size=file_size,
                mime_type=mime_type,
                checksum_md5=checksum_md5,
                storage_url=storage_url,
                metadata=metadata
            )

        except S3Error as e:
            raise Exception(f"Erro no upload MinIO: {e}")

    async def download_file(self, file_path: str) -> BinaryIO:
        """Download do MinIO"""
        try:
            response = self.client.get_object(self.bucket_name, file_path)
            return io.BytesIO(response.read())
        except S3Error as e:
            raise Exception(f"Erro no download MinIO: {e}")

    async def delete_file(self, file_path: str) -> bool:
        """Remove arquivo do MinIO"""
        try:
            self.client.remove_object(self.bucket_name, file_path)
            return True
        except S3Error as e:
            raise Exception(f"Erro ao deletar arquivo MinIO: {e}")

    async def file_exists(self, file_path: str) -> bool:
        """Verifica existência no MinIO"""
        try:
            self.client.stat_object(self.bucket_name, file_path)
            return True
        except S3Error:
            return False

    async def get_file_url(self, file_path: str, expires_in: int = 3600) -> str:
        """Gera URL assinada (presigned URL)"""
        try:
            return self.client.presigned_get_object(
                self.bucket_name,
                file_path,
                expires=timedelta(seconds=expires_in)
            )
        except S3Error as e:
            raise Exception(f"Erro ao gerar URL MinIO: {e}")

    async def get_file_metadata(self, file_path: str) -> dict:
        """Obtém metadados do MinIO"""
        try:
            stat = self.client.stat_object(self.bucket_name, file_path)
            return {
                "size": stat.size,
                "etag": stat.etag,
                "content_type": stat.content_type,
                "last_modified": stat.last_modified,
                "metadata": stat.metadata
            }
        except S3Error as e:
            raise Exception(f"Erro ao obter metadados MinIO: {e}")


# ===== OCI IMPLEMENTATION =====

try:
    import oci
    from oci.object_storage import ObjectStorageClient
    from oci.object_storage.models import CreatePreauthenticatedRequestDetails
    
    HAS_OCI = True
except ImportError:
    HAS_OCI = False


class OCIStorageBackend(StorageBackend):
    """Implementação para OCI Object Storage"""

    def __init__(
        self,
        config: dict,
        namespace: str,
        bucket_name: str
    ):
        if not HAS_OCI:
            raise ImportError("oci package não instalado. Execute: pip install oci")
            
        self.config = oci.config.from_file() if config is None else config
        self.client = ObjectStorageClient(self.config)
        self.namespace = namespace
        self.bucket_name = bucket_name

    async def upload_file(
        self,
        file: BinaryIO,
        destination_path: str,
        mime_type: str,
        metadata: Optional[dict] = None
    ) -> StorageFile:
        """Upload para OCI"""
        try:
            file.seek(0, os.SEEK_END)
            file_size = file.tell()
            file.seek(0)
            checksum_md5 = self.calculate_md5(file)

            self.client.put_object(
                namespace_name=self.namespace,
                bucket_name=self.bucket_name,
                object_name=destination_path,
                put_object_body=file,
                content_type=mime_type,
                opc_meta=metadata or {}
            )

            storage_url = await self.get_file_url(destination_path)

            return StorageFile(
                file_path=destination_path,
                file_size=file_size,
                mime_type=mime_type,
                checksum_md5=checksum_md5,
                storage_url=storage_url,
                metadata=metadata
            )

        except Exception as e:
            raise Exception(f"Erro no upload OCI: {e}")

    async def download_file(self, file_path: str) -> BinaryIO:
        """Download do OCI"""
        try:
            response = self.client.get_object(
                namespace_name=self.namespace,
                bucket_name=self.bucket_name,
                object_name=file_path
            )
            return io.BytesIO(response.data.content)
        except Exception as e:
            raise Exception(f"Erro no download OCI: {e}")

    async def delete_file(self, file_path: str) -> bool:
        """Remove arquivo do OCI"""
        try:
            self.client.delete_object(
                namespace_name=self.namespace,
                bucket_name=self.bucket_name,
                object_name=file_path
            )
            return True
        except Exception as e:
            raise Exception(f"Erro ao deletar arquivo OCI: {e}")

    async def file_exists(self, file_path: str) -> bool:
        """Verifica existência no OCI"""
        try:
            self.client.head_object(
                namespace_name=self.namespace,
                bucket_name=self.bucket_name,
                object_name=file_path
            )
            return True
        except Exception:
            return False

    async def get_file_url(self, file_path: str, expires_in: int = 3600) -> str:
        """Gera PAR (Pre-Authenticated Request)"""
        try:
            par_details = CreatePreauthenticatedRequestDetails(
                name=f"temp_{uuid.uuid4().hex[:8]}",
                access_type="ObjectRead",
                time_expires=datetime.utcnow() + timedelta(seconds=expires_in),
                object_name=file_path
            )
            
            par = self.client.create_preauthenticated_request(
                namespace_name=self.namespace,
                bucket_name=self.bucket_name,
                create_preauthenticated_request_details=par_details
            )
            
            return par.data.access_uri
        except Exception as e:
            raise Exception(f"Erro ao gerar URL OCI: {e}")

    async def get_file_metadata(self, file_path: str) -> dict:
        """Obtém metadados do OCI"""
        try:
            response = self.client.head_object(
                namespace_name=self.namespace,
                bucket_name=self.bucket_name,
                object_name=file_path
            )
            return {
                "size": int(response.headers.get("Content-Length", 0)),
                "etag": response.headers.get("ETag"),
                "content_type": response.headers.get("Content-Type"),
                "last_modified": response.headers.get("Last-Modified"),
                "metadata": response.headers
            }
        except Exception as e:
            raise Exception(f"Erro ao obter metadados OCI: {e}")