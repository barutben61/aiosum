from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.schemas.memory import ConversationCreate, ConversationResponse, ConversationMessage
from app.services.conversation_service import ConversationService

router = APIRouter()

@router.post("/", response_model=ConversationResponse)
async def create_conversation(
    conversation_data: ConversationCreate,
    db: Session = Depends(get_db)
):
    """Create a new conversation"""
    conversation_service = ConversationService(db)
    return await conversation_service.create_conversation(conversation_data)

@router.get("/user/{user_id}", response_model=List[ConversationResponse])
async def get_user_conversations(
    user_id: int,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get all conversations for a user"""
    conversation_service = ConversationService(db)
    return conversation_service.get_user_conversations(user_id, skip, limit)

@router.get("/{conversation_id}")
async def get_conversation(
    conversation_id: str,
    db: Session = Depends(get_db)
):
    """Get a specific conversation with messages"""
    conversation_service = ConversationService(db)
    return await conversation_service.get_conversation_with_messages(conversation_id)

@router.post("/{conversation_id}/messages")
async def add_message(
    conversation_id: str,
    message: ConversationMessage,
    db: Session = Depends(get_db)
):
    """Add a message to conversation"""
    conversation_service = ConversationService(db)
    return await conversation_service.add_message(conversation_id, message)

@router.delete("/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    db: Session = Depends(get_db)
):
    """Delete a conversation"""
    conversation_service = ConversationService(db)
    success = await conversation_service.delete_conversation(conversation_id)
    if not success:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"message": "Conversation deleted successfully"}
