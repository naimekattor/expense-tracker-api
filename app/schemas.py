from datetime import date as date_type
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field

TransactionType = Literal["income", "expense"]


class UserRegister(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=4, max_length=72)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: EmailStr


class Token(BaseModel):
    access_token: str
    token_type: str


class TransactionCreate(BaseModel):
    title: str = Field(min_length=1)
    amount: float = Field(gt=0)
    type: TransactionType
    category: str = Field(min_length=1)
    date: date_type = Field(default_factory=date_type.today)


class TransactionUpdate(BaseModel):
    title: str = Field(min_length=1)
    amount: float = Field(gt=0)
    type: TransactionType
    category: str = Field(min_length=1)
    date: date_type


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    amount: float
    type: str
    category: str
    date: date_type
    owner_id: int
