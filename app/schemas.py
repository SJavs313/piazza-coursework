from pydantic import BaseModel, ConfigDict, EmailStr, Field, AwareDatetime
from datetime import datetime
from typing import Literal

TopicName = Literal["Politics", "Health", "Sport", "Tech"]
PostStatus = Literal["Live", "Expired"]


# Request body for registration.
class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=6)

# Request body for login.
class UserLogin(BaseModel):
    email: EmailStr
    password: str


# Response body for a user.
# Notice that the password is not included.
class UserResponse(BaseModel):
    user_id: int
    name: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


# Response body returned after login.
class TokenResponse(BaseModel):
    access_token: str
    token_type: str

# Request body for post creation.
# pattern=r"\S" ensures that titles, message bodies must contain non-whitespace text.
class PostCreate(BaseModel):
    title: str = Field(min_length=1, pattern=r"\S")
    body: str = Field(min_length=1, pattern=r"\S")
    topics: list[TopicName] = Field(min_length=1)
    expires_at: AwareDatetime

# Request body for creating a comment on a post.
class CommentCreate(BaseModel):
    body: str = Field(min_length=1, pattern=r"\S")    

# Response body for a comment.
class CommentResponse(BaseModel):
    comment_id: int
    user_id: int
    post_id: int
    body: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

# Response body for a post.
class PostResponse(BaseModel):
    post_id: int
    user_id: int
    title: str
    body: str
    topics: list[TopicName]
    created_at: datetime
    expires_at: datetime
    status: PostStatus
    likes: int
    dislikes: int
    comments: list[CommentResponse]

# Request body for reacting to a post.
class ReactionCreate(BaseModel):
    value: Literal["like", "dislike"]        

# Response containing the updated reaction counts.
class ReactionResponse(BaseModel):
    post_id: int
    likes: int
    dislikes: int    