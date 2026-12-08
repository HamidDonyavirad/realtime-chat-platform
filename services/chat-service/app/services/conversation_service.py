from sqlalchemy.ext.asyncio import AsyncSession


from app.repositories.conversation_repo import ConversationRepository
from app.repositories.conversation_member_repo import ConversationMemberRepository

async def create_direct_conversation(user1:user_id, user2:user_id) -> Conversation:
    if user1 == user2:
        raise Exception("user1 and user2 are equal")
