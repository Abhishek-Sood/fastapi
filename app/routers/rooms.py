from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.room import Room
from app.models.hotel import Hotel
from app.models.user import User
from app.schemas.room import RoomCreate, RoomResponse
from app.core.security import get_current_user

router = APIRouter(prefix="/hotels", tags=["Rooms"])


@router.post("/{hotel_id}/rooms", response_model=RoomResponse)
def create_room(
    hotel_id: int,
    room_data: RoomCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Creates a new room for the specified hotel.
    Ensures the hotel exists before adding the room.
    Returns the created room.
    """
    hotel = db.query(Hotel).filter(Hotel.id == hotel_id).first()

    if not hotel:
        raise HTTPException(status_code=404, detail="Hotel not found")

    room = Room(
        hotel_id=hotel_id,
        room_number=room_data.room_number,
        price=room_data.price,
        is_available=room_data.is_available
    )

    db.add(room)
    db.commit()
    db.refresh(room)

    return room


@router.get("/{hotel_id}/rooms", response_model=list[RoomResponse])
def get_rooms(
    hotel_id: int,
    db: Session = Depends(get_db)
):
    """
    Retrieves all rooms for the specified hotel.
    Ensures the hotel exists before fetching the rooms.
    Returns a list of rooms associated with the hotel.
    """
    hotel = db.query(Hotel).filter(Hotel.id == hotel_id).first()

    if not hotel:
        raise HTTPException(status_code=404, detail="Hotel not found")

    return db.query(Room).filter(Room.hotel_id == hotel_id).all()
