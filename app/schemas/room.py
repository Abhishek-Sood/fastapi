from pydantic import BaseModel


class RoomCreate(BaseModel):
    room_number: int
    price: float
    is_available: bool = True


class RoomResponse(BaseModel):
    id: int
    hotel_id: int
    room_number: int
    price: float
    is_available: bool

    model_config = {
        "from_attributes": True
    }
