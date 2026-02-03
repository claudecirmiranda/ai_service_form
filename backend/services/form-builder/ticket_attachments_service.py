# backend\services\form-builder\ticket_attachments_service.py

import io
import uuid
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import UploadFile, HTTPException
from datetime import datetime

from models import TicketAttachment, Ticket
from storage_factory import StorageFactory, get_storage_settings
from storage_abstraction import StorageFile


async def upload_ticket_attachment(
    db: AsyncSession,
    ticket_id: str,
    uploaded_by: str,
    file: UploadFile,
    form_field_name: str = None,
    description: str = None
) -> TicketAttachment:
    """
    Faz upload de arquivo e cria registro de TicketAttachment
    """
    try:
        print(f"📎 [SERVICE] Iniciando upload...")
        print(f"   Ticket ID: {ticket_id}")
        print(f"   File: {file.filename}")
        print(f"   Size: {file.size if hasattr(file, 'size') else 'unknown'}")
        print(f"   Content-Type: {file.content_type}")
        
        # 1) Verificar se ticket existe
        result = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
        ticket = result.scalar_one_or_none()
        if not ticket:
            raise HTTPException(status_code=404, detail=f"Ticket {ticket_id} não encontrado")
        
        print(f"✅ [SERVICE] Ticket encontrado: {ticket.ticket_number}")
        
        # 2) Validação básica
        settings = get_storage_settings()
        
        # Ler conteúdo do arquivo
        contents = await file.read()
        file_size = len(contents)
        
        print(f"📊 [SERVICE] Tamanho do arquivo: {file_size} bytes ({file_size / 1024:.2f} KB)")
        
        if file.content_type not in settings.allowed_mime_types_list:
            raise HTTPException(
                status_code=400, 
                detail=f"Tipo de arquivo não permitido: {file.content_type}"
            )
        
        if file_size > settings.max_file_size_bytes:
            raise HTTPException(
                status_code=400, 
                detail=f"Arquivo excede tamanho máximo permitido ({settings.max_file_size_mb}MB)"
            )
        
        print(f"✅ [SERVICE] Validações passaram")
        
        # 3) Instancia Storage
        storage = StorageFactory.get_storage(settings)
        
        # 4) Gera nome único e caminho
        stored_filename = storage.generate_unique_filename(file.filename)
        storage_path = storage.build_storage_path(ticket_id, stored_filename)
        
        print(f"💾 [SERVICE] Storage path: {storage_path}")
        
        # 5) Upload físico
        storage_file: StorageFile = await storage.upload_file(
            file=io.BytesIO(contents),
            destination_path=storage_path,
            mime_type=file.content_type,
            metadata={
                "ticket_id": ticket_id,
                "original_filename": file.filename,
                "uploaded_by": uploaded_by
            }
        )
        
        print(f"✅ [SERVICE] Upload físico concluído")
        
        # 6) Cria registro no banco
        attachment = TicketAttachment(
            id=uuid.uuid4(),
            ticket_id=uuid.UUID(ticket_id),
            uploaded_by=uuid.UUID(uploaded_by),
            original_filename=file.filename,
            stored_filename=stored_filename,
            file_path=storage_path,
            file_size=file_size,
            mime_type=file.content_type,
            file_extension=storage.get_file_extension(file.filename),
            storage_type=settings.storage_type,
            storage_bucket=getattr(settings, f"{settings.storage_type}_bucket_name", None),
            storage_url=storage_file.storage_url,
            checksum_md5=storage_file.checksum_md5,
            description=description,
            form_field_name=form_field_name,
            is_virus_scanned=False,
            scan_result=None,
        )
        
        db.add(attachment)
        await db.commit()
        await db.refresh(attachment)
        
        print(f"✅ [SERVICE] Registro criado no banco: {attachment.id}")
        
        return attachment
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ [SERVICE] Erro inesperado: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Erro ao fazer upload: {str(e)}")


async def get_ticket_attachments(db: AsyncSession, ticket_id: str) -> List[TicketAttachment]:
    """
    Lista todos attachments de um ticket
    """
    result = await db.execute(
        select(TicketAttachment)
        .where(TicketAttachment.ticket_id == ticket_id)
        .where(TicketAttachment.is_deleted == False)
        .order_by(TicketAttachment.created_at.desc())
    )
    return result.scalars().all()


async def download_ticket_attachment(db: AsyncSession, attachment_id: str) -> StorageFile:
    """
    Retorna arquivo para download via StorageBackend
    """
    result = await db.execute(
        select(TicketAttachment).where(TicketAttachment.id == attachment_id)
    )
    attachment: TicketAttachment = result.scalar_one_or_none()
    
    if not attachment:
        raise HTTPException(status_code=404, detail="Attachment não encontrado")
    
    if attachment.is_deleted:
        raise HTTPException(status_code=404, detail="Attachment foi deletado")

    storage = StorageFactory.get_storage(get_storage_settings())
    file_stream = await storage.download_file(attachment.file_path)
    
    return StorageFile(
        file_path=file_stream,  # BytesIO
        file_size=attachment.file_size,
        mime_type=attachment.mime_type,
        checksum_md5=attachment.checksum_md5,
        storage_url=attachment.storage_url,
    )


async def delete_ticket_attachment(db: AsyncSession, attachment_id: str) -> bool:
    """
    Deleta arquivo do storage e remove registro do banco (soft delete)
    """
    result = await db.execute(
        select(TicketAttachment).where(TicketAttachment.id == attachment_id)
    )
    attachment: TicketAttachment = result.scalar_one_or_none()
    
    if not attachment:
        raise HTTPException(status_code=404, detail="Attachment não encontrado")

    # Soft delete
    attachment.is_deleted = True
    attachment.deleted_at = datetime.utcnow()
    
    # Opcional: deletar arquivo físico também
    # storage = StorageFactory.get_storage(get_storage_settings())
    # await storage.delete_file(attachment.file_path)
    
    await db.commit()
    return True