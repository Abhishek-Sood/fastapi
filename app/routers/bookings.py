from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.booking import Booking
from app.models.room import Room
from app.models.user import User
from app.schemas.booking import BookingCreate, BookingResponse
from app.core.security import get_current_user
from datetime import date
from app.core.exceptions import BookingConflictException
from fastapi import BackgroundTasks

router = APIRouter(prefix="/bookings", tags=["Bookings"])


@router.post("/", response_model=BookingResponse)
def create_booking(
    booking_data: BookingCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Creates a new booking for the specified room and date range.
    Ensures the room is available and the booking dates are valid.
    Logs the booking activity as a background task.
    """
    # Reset room availability for non-overlapping bookings
    def reset_room_availability(db: Session):
        """
        Reset the availability of rooms whose booking period has ended.
        """
        today = date.today()
        expired_bookings = db.query(Booking).filter(Booking.to_date < today).all()

        for booking in expired_bookings:
            room = db.query(Room).filter(Room.id == booking.room_id).first()
            if room and not room.is_available:
                room.is_available = True

        db.commit()

    reset_room_availability(db)

    room = db.query(Room).filter(Room.id == booking_data.room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    if not room.is_available:
        raise BookingConflictException("Room is currently unavailable")

    if booking_data.from_date >= booking_data.to_date:
        raise BookingConflictException("Invalid booking date range")

    overlapping_booking = db.query(Booking).filter(
        Booking.room_id == booking_data.room_id,
        Booking.to_date > booking_data.from_date,
        Booking.from_date < booking_data.to_date
    ).first()

    if overlapping_booking:
        raise BookingConflictException(
            "Room already booked for the selected dates"
        )

    booking = Booking(
        user_id=current_user.id,
        room_id=booking_data.room_id,
        from_date=booking_data.from_date,
        to_date=booking_data.to_date,
        status="confirmed"
    )

    db.add(booking)
    db.commit()
    db.refresh(booking)

    room.is_available = False
    db.commit()

    db.refresh(booking)

    # Background Task
    background_tasks.add_task(
        log_booking_activity,
        current_user.email,
        booking.id
    )

    return booking



@router.get("/me", response_model=list[BookingResponse])
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Retrieves all bookings made by the current user.
    Returns a list of bookings associated with the user's account.
    """
    return db.query(Booking).filter(
        Booking.user_id == current_user.id
    ).all()


def log_booking_activity(user_email: str, booking_id: int):
    """
    Logs booking activity to a file for auditing purposes.
    Records the user email and booking ID in a log file.
    """
    with open("booking_logs.txt", "a") as file:
        file.write(
            f"User {user_email} created booking {booking_id}\n"
        )
