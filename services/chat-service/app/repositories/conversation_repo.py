from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from sqlalchemy import select
from datetime import datetime,timezone
from sqlalchemy.orm import selectinload,aliased

from app.models.conversation_model import Conversation,ConversationType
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


    async def get_conversations_by_user_id(self,user_id: UUID,limit:int,offset:int) -> list[Conversation]:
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



    async def get_direct_conversation(self,user1_id:UUID,user2_id:UUID) -> Conversation|None:
        aliased_user1 = aliased(ConversationMember)
        aliased_user2 = aliased(ConversationMember)
        query = select(Conversation).join(
            aliased_user1,
            Conversation.id == aliased_user1.conversation_id
        ).join(
            aliased_user2,
            Conversation.id == aliased_user2.conversation_id
        ).where(
            aliased_user1.user_id == user1_id,
            aliased_user2.user_id == user2_id,
            Conversation.deleted_at.is_(None),
            Conversation.type==ConversationType.direct
        )
        result = await self.db.execute(query)
        conversation = result.scalar_one_or_none()
        return conversation

