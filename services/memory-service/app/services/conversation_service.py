from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from app.models.memory import Conversation, ConversationMessage
from app.schemas.memory import ConversationCreate, ConversationMessage as ConversationMessageSchema
from app.services.vector_service import VectorService
from datetime import datetime

class ConversationService:
    def __init__(self, db: Session):
        self.db = db
        self.vector_service = VectorService()

    async def create_conversation(self, conversation_data: ConversationCreate) -> Conversation:
        """Create a new conversation"""
        db_conversation = Conversation(
            user_id=conversation_data.user_id,
            conversation_id=conversation_data.conversation_id,
            title=conversation_data.title
        )
        
        self.db.add(db_conversation)
        self.db.commit()
        self.db.refresh(db_conversation)
        
        return db_conversation

    def get_user_conversations(self, user_id: int, skip: int = 0, limit: int = 50) -> List[Conversation]:
        """Get all conversations for a user"""
        return self.db.query(Conversation)\
            .filter(Conversation.user_id == user_id, Conversation.is_active == True)\
            .order_by(desc(Conversation.updated_at))\
            .offset(skip)\
            .limit(limit)\
            .all()

    async def get_conversation_with_messages(self, conversation_id: str) -> dict:
        """Get conversation with all messages"""
        conversation = self.db.query(Conversation)\
            .filter(Conversation.conversation_id == conversation_id)\
            .first()
        
        if not conversation:
            return None
        
        messages = self.db.query(ConversationMessage)\
            .filter(ConversationMessage.conversation_id == conversation_id)\
            .order_by(ConversationMessage.created_at)\
            .all()
        
        return {
            "conversation": conversation,
            "messages": messages
        }

    async def add_message(self, conversation_id: str, message: ConversationMessageSchema) -> ConversationMessage:
        """Add a message to conversation"""
        # Store message in vector database for search
        vector_id = await self.vector_service.store_memory(
            memory_id=0,  # Will be updated with actual message ID
            content=message.content,
            meta_data={
                "conversation_id": conversation_id,
                "role": message.role,
                **message.meta_data
            }
        )
        
        db_message = ConversationMessage(
            conversation_id=conversation_id,
            role=message.role,
            content=message.content,
            vector_id=vector_id,
            meta_data=message.meta_data
        )
        
        self.db.add(db_message)
        self.db.commit()
        self.db.refresh(db_message)
        
        # Update conversation
        conversation = self.db.query(Conversation)\
            .filter(Conversation.conversation_id == conversation_id)\
            .first()
        
        if conversation:
            conversation.message_count += 1
            conversation.updated_at = datetime.utcnow()
            self.db.commit()
        
        return db_message

    async def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation"""
        conversation = self.db.query(Conversation)\
.filter(Conversation.conversation_id == conversation_id)\
            .first()
        
        if not conversation:
            return False
        
        # Delete messages from vector database
        messages = self.db.query(ConversationMessage)\
            .filter(ConversationMessage.conversation_id == conversation_id)\
            .all()
        
        for message in messages:
            if message.vector_id:
                await self.vector_service.delete_memory(message.vector_id)
        
        # Soft delete conversation
        conversation.is_active = False
        self.db.commit()
        
        return True
