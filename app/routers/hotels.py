from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.hotel import Hotel
from app.models.user import User
from app.core.security import get_current_user
# from app.dependencies import get_current_admin
from app.schemas.hotel import HotelCreate, HotelResponse
router = APIRouter(prefix="/hotels", tags=["Hotels"])


@router.post("/", response_model=HotelResponse)
def create_hotel(hotel_data: HotelCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Creates a new hotel with the provided name and location.
    Associates the hotel with the current user as the owner.
    Returns the created hotel.
    """
    hotel = Hotel(
        name=hotel_data.name,
        location=hotel_data.location,
        owner_id=current_user.id
    )

    db.add(hotel)
    db.commit()
    db.refresh(hotel)

    return hotel


@router.get("/")
def get_hotels(db: Session = Depends(get_db)):
    """
    Retrieves a list of all hotels in the database.
    Returns a list of hotel objects.
    """
    return db.query(Hotel).all()


@router.get("/{hotel_id}")
def get_hotel(
    hotel_id: int,
    db: Session = Depends(get_db),    
):
    """
    Retrieves a specific hotel by its ID.
    Raises HTTPException if the hotel is not found.
    Returns the hotel object.
    """
    hotel = db.query(Hotel).filter(Hotel.id == hotel_id).first()

    if not hotel:
        raise HTTPException(status_code=404, detail="Hotel not found")

    return hotel


@router.delete("/{hotel_id}")
def delete_hotel(
    hotel_id: int,
    db: Session = Depends(get_db),
    # current_admin: User = Depends(get_current_admin)
):
    """
    Deletes a specific hotel by its ID.
    Raises HTTPException if the hotel is not found.
    Returns a success message upon deletion.
    """
    hotel = db.query(Hotel).filter(Hotel.id == hotel_id).first()

    if not hotel:
        raise HTTPException(status_code=404, detail="Hotel not found")

    db.delete(hotel)
    db.commit()

    return {"message": "Hotel deleted successfully"}
