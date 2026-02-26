from fastapi import FastAPI
from app.routers import auth
from app.routers import hotels
from app.routers import rooms
from app.routers import bookings



app = FastAPI(title="StaySmart API")

app.include_router(auth.router)
app.include_router(hotels.router)
app.include_router(rooms.router)
app.include_router(bookings.router)


@app.get("/")
def root():
    return {"message": "StaySmart Backend Running"}