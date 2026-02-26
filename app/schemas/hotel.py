from pydantic import BaseModel


class HotelCreate(BaseModel):
    name: str
    location: str


class HotelResponse(BaseModel):
    id: int
    name: str
    location: str
    owner_id: int

    model_config = {
        "from_attributes": True
    }
