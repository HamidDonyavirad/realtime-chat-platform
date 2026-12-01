from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from sqlalchemy import select
from datetime import datetime,timezone

from app.models.message_model import Message



class MessageRepository:
    def __init__(self,db: AsyncSession):
        self.db = db

    async def create_message(self,message: Message) -> Message:
        self.db.add(message)
        await self.db.flush()
        return message

    async def get_message_by_id(self,message_id: UUID) -> Message|None:
        query = select(Message).where(Message.id == message_id)
        result = await self.db.execute(query)
        message = result.scalar_one_or_none()
        if message is not None:
            if message.deleted_at is  not None:
                return None
        return message

    async def get_messages_by_conversation_id(self,conversation_id:UUID,limit:int,offset:int) -> list[Message]:
        query = select(Message).where(
            Message.conversation_id == conversation_id).order_by(
            Message.created_at.desc(), Message.id.desc()
        ).limit(limit).offset(offset)
        result = await self.db.execute(query)
        messages = result.scalars().all()
        return messages


    async def delete_message_by_id(self,message_id: UUID) -> Message|None:
        query = select(Message).where(Message.id == message_id)
        result = await self.db.execute(query)
        message = result.scalar_one_or_none()
        if message is None:
            return None
        else:
            message.deleted_at = datetime.now(timezone.utc)
            await self.db.flush()
            return message



    async def update_message_by_id(self,message_id: UUID,content:str) -> Message | None:
        query = select(Message).where(Message.id == message_id)
        result = await self.db.execute(query)
        message = result.scalar_one_or_none()
        if message is not None:
            if message.deleted_at is  not None:
                return None
        if message is None:
            return None
        message.content = content
        message.updated_at = datetime.now(timezone.utc)
        await self.db.flush()
        return message

