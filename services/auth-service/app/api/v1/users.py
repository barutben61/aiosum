from fastapi import APIRouter

router = APIRouter()

@router.get("/me")
async def get_current_user():
    return {"message": "Get current user - coming soon"}

@router.get("/")
async def get_users():
    return {"message": "Get users list - coming soon"}

@router.get("/{user_id}")
async def get_user(user_id: int):
    return {"message": f"Get user {user_id} - coming soon"}

@router.put("/{user_id}")
async def update_user(user_id: int):
    return {"message": f"Update user {user_id} - coming soon"}

@router.delete("/{user_id}")
async def delete_user(user_id: int):
    return {"message": f"Delete user {user_id} - coming soon"}
