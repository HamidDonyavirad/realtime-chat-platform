from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.repositories.conversation_repo import ConversationRepository
from app.repositories.conversation_member_repo import ConversationMemberRepository
from app.models.conversation_model import Conversation,ConversationType
from app.models.conversation_member_model  import ConversationMember,ConversationMemberRole


class ConversationService:
    def __init__(self,
                 conversation_repo:ConversationRepository,
                 member_repo:ConversationMemberRepository,
                 db:AsyncSession
                 ):
        self.conversation_repo = conversation_repo
        self.member_repo = member_repo
        self.db = db

    async def create_direct_conversation(self,user1_id:UUID, user2_id:UUID) -> Conversation:
        if user1_id == user2_id:
            raise ValueError("A user cannot create a conversation with themselves")

        try:
            existing_conversation = await self.conversation_repo.get_direct_conversation(user1_id,user2_id)

            if existing_conversation is not None:
                member_conversation_user1 = await self.member_repo.get_member(
                existing_conversation.id,
                user1_id,
                    )

                member_conversation_user2 = await self.member_repo.get_member(
                existing_conversation.id,
                user2_id,
                        )

                if member_conversation_user1 is None or member_conversation_user2 is None:
                    raise ValueError("member not exist")

                await self.member_repo.reactivate_member(member_conversation_user1)
                await self.member_repo.reactivate_member(member_conversation_user2)
                conversation = existing_conversation

            else:
                new_conversation = Conversation(
                    type=ConversationType.direct,
                    title=None,
                    description=None,
                )
                created_conversation = await self.conversation_repo.create_conversation(new_conversation,)

                new_conversation_member1 = ConversationMember(
                    conversation_id=created_conversation.id,
                    user_id=user1_id,
                    role=ConversationMemberRole.member,
                )

                new_conversation_member2 = ConversationMember(
                    conversation_id=created_conversation.id,
                    user_id=user2_id,
                    role=ConversationMemberRole.member,
                )

                await self.member_repo.add_member_to_conversation(new_conversation_member1)
                await self.member_repo.add_member_to_conversation(new_conversation_member2)
                conversation = created_conversation


            await self.db.commit()
            return conversation


        except Exception:
            await self.db.rollback()
            raise


