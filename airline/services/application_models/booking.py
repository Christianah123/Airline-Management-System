from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
import uuid

from airline.models import Booking
from airline.services.application_models.base import BaseResponse

@dataclass
class CreateBookingRequest:
    flight_code: str
    passenger_email: str
    price: float
    cabin_class: str
    passenger_nin: Optional[str]
    date_to_travel: Optional[datetime] = None
    booking_reference: Optional[str] = None



@dataclass
class CreateBookingResponse(BaseResponse):
    # booking_id: Optional[uuid.UUID] = None
    passenger_email: str 
    booking_reference: str = None
    passenger_nin: str = None
    flight_code: str = None
    price: float = None
    date_to_travel: datetime = None
    cabin_class: str = None    

@dataclass
class UpdateBookingRequest:
    price: float
    date_to_travel: str
    cabin_class: str

@dataclass
class UpdateBookingResponse(BaseResponse):
    booking_reference: str
    passenger_nin: str
    flight_code: str
    price: float
    cabin_class: str
    date_to_travel: datetime = None
   

@dataclass
class GetBookingRequest:
    booking_reference: str

@dataclass
class GetBookingResponse(BaseResponse):
    booking_reference: str
    passenger_id: str
    flight_code: str
    price: float
    date_to_travel: str
    cabin_class: str

@dataclass
class ListBookingsResponse(BaseResponse):
    bookings: List[Booking]