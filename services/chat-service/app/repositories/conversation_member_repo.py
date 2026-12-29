from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from sqlalchemy import select,exists
from datetime import datetime,timezone

from app.models.conversation_member_model import ConversationMember,ConversationMemberRole


class ConversationMemberRepository:
    def __init__(self, db: AsyncSession):
        self.db = db


    async def add_member_to_conversation(self,member:ConversationMember)->ConversationMember:
        self.db.add(member)
        await self.db.flush()
        return member


    async def get_member(self,conversation_id:UUID,user_id:UUID)->ConversationMember|None:
        query = select(ConversationMember).where(
            ConversationMember.conversation_id == conversation_id,
            ConversationMember.user_id == user_id)
        result = await self.db.execute(query)
        member = result.scalar_one_or_none()

        return member


    async def get_active_member(self,conversation_id:UUID,user_id:UUID)->ConversationMember|None:
        query = select(ConversationMember).where(
            ConversationMember.conversation_id == conversation_id,
            ConversationMember.user_id == user_id,
            ConversationMember.left_at.is_(None)
        )
        result = await self.db.execute(query)
        member = result.scalar_one_or_none()
        return member


    async def get_conversation_members(self,conversation_id:UUID)->list[ConversationMember]:
        query = select(ConversationMember).where(
            ConversationMember.conversation_id == conversation_id,
            ConversationMember.left_at.is_(None))
        result = await self.db.execute(query)
        members = result.scalars().all()
        return members


    async def is_member_in_conversation(self,conversation_id:UUID,user_id:UUID)->bool:
        query = select(exists()).where(
            ConversationMember.conversation_id == conversation_id,
            ConversationMember.user_id == user_id,
            ConversationMember.left_at.is_(None)
        )
        result = await self.db.execute(query)
        return bool(result.scalar())


    async def leave_conversation(self,conversation_id:UUID,user_id:UUID)->bool:
        member = await self.get_active_member(conversation_id,user_id)
        if member is None:
            return False
        member.left_at = datetime.now(timezone.utc)
        await self.db.flush()
        return True


    async def update_member_role(
            self,conversation_id:UUID,
            user_id:UUID,
            member_role:ConversationMemberRole
    )->ConversationMember|None:

        member = await self.get_active_member(conversation_id, user_id)
        if member is None:
            return None
        member.role = member_role
        await self.db.flush()
        return member


    async def reactivate_member(self,conversation_member:ConversationMember)->ConversationMember|None:

        if conversation_member.left_at is  not None:
            conversation_member.left_at = None
            conversation_member.leave_reason = None
            await self.db.flush()
        return conversation_member