from pydantic import BaseModel
from typing import Optional, List

# --- INPUT SCHEMAS 

class CommentCreate(BaseModel):
    commentary: str

class TagCreate(BaseModel):
    tag: str 

# --- OUTPUT SCHEMAS 

class UserShow(BaseModel):
    username: str
    
    class Config:
        from_attributes = True

class CommentShow(BaseModel):
    commentary: str
    commentator: UserShow

    class Config:
        from_attributes = True

class PostShow(BaseModel):
    id: int
    title: str
    text: str
    image_url: Optional[str] = None
    author: UserShow
    comments: List[CommentShow] = []
    tags: List[str] = []

    class Config:
        from_attributes = True

class FriendShow(BaseModel):
    username: str

    class Config:
        from_attributes = True

class ProfileShow(BaseModel):
    id: int
    bio: str
    favorite_games: str
    best_friend: Optional[FriendShow] = None

    class Config:
        from_attributes = True