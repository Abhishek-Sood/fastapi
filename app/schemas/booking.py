from pydantic import BaseModel
from datetime import date


class BookingCreate(BaseModel):
    room_id: int
    from_date: date
    to_date: date


class BookingResponse(BaseModel):
    id: int
    user_id: int
    room_id: int
    from_date: date
    to_date: date
    status: str

    model_config = {
        "from_attributes": True
    }