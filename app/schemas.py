
from pydantic import BaseModel, ConfigDict, Field


class BookCreate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    title: str = Field(min_length=1)
    author: str = Field(min_length=1)
    price: float = Field(gt=0, allow_inf_nan=False)


# Atualização de livros pelo título
class BookUpdate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    current_title: str = Field(min_length=1)
    title: str = Field(min_length=1)
    author: str = Field(min_length=1)
    price: float = Field(gt=0, allow_inf_nan=False)

class BookResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    price: float
    status: str
    customer_id: int | None


class CustomerCreate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    name: str = Field(min_length=1)
    email: str = Field(min_length=1)


class CustomerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str


class SaleRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    title: str = Field(min_length=1)
    customer_name: str = Field(min_length=1)
