from sqlmodel import SQLModel

class UserBase(SQLModel):
    email: str

class UserCreate(UserBase):
    password_hash: str
    pass

class UserPublic(UserBase):
    id: int