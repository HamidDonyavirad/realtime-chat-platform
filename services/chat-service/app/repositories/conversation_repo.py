from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from sqlalchemy import select
from datetime import datetime,timezone
from sqlalchemy.orm import selectinload

from app.models.conversation_model import Conversation
from app.models.conversation_member_model import ConversationMember

class ConversationRepository:
    def __init__(self,db:AsyncSession):
        self.db = db

    async def create_conversation(self,conversation:Conversation) -> Conversation:
        self.db.add(conversation)
        await self.db.flush()
        return conversation

    async def get_conversation_by_id(self,conversation_id: UUID) -> Conversation|None:
        query = select(Conversation).options(selectinload(Conversation.conversation_members)
        ).where(Conversation.id == conversation_id)
        result = await self.db.execute(query)
        conversation = result.scalar_one_or_none()
        if conversation is not None:
            if conversation.deleted_at is  not None:
                return None
        return conversation


    async def get_conversations_by_user_id(self,user_id: int,limit:int,offset:int) -> list[Conversation]:
        query = select(Conversation).join(ConversationMember).where(
            ConversationMember.user_id==user_id,
            ConversationMember.left_at.is_(None),
            Conversation.deleted_at.is_(None)
        ).order_by(
            Conversation.created_at.desc(), Conversation.id.desc()).limit(limit).offset(offset)
        result = await self.db.execute(query)
        conversations = result.scalars().all()
        return conversations


    async def update_conversation_by_id(self,conversation_id: UUID,title:str,description:str) -> Conversation | None:
        query = select(Conversation).where(Conversation.id == conversation_id)
        result = await self.db.execute(query)
        conversation = result.scalar_one_or_none()
        if conversation is None:
            return None
        if conversation.deleted_at is not None:
            return None

        conversation.title = title
        conversation.description = description
        await self.db.flush()

        return conversation

    async def delete_conversation_by_id(self,conversation_id: UUID) -> Conversation|None:
        query = select(Conversation).where(Conversation.id == conversation_id)
        result = await self.db.execute(query)
        conversation = result.scalar_one_or_none()
        if conversation is None:
            return None
        if conversation.deleted_at is not None:
            return None

        conversation.deleted_at = datetime.now(timezone.utc)
        await self.db.flush()
        return conversation






