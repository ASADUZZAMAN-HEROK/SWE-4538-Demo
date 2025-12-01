from sqlmodel import SQLModel

class UserBase(SQLModel):
    email: str

class UserCreate(UserBase):
    password: str
    pass

class UserPublic(UserBase):
    id: int

class Token(SQLModel):
    access_token: str
    token_type: str