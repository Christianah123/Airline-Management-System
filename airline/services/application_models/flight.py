from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

from airline.models import Flight
from airline.services.application_models.base import BaseResponse

@dataclass
class CreateFlightRequest:
    flight_code: str
    origin: str
    destination: str
    departure_time: datetime
    arrival_time: datetime

@dataclass
class CreateFlightResponse(BaseResponse):
    flight_code: Optional[str] = None
    origin: Optional[str] = None
    destination: Optional[str] = None
    departure_time: Optional[datetime] = None
    arrival_time: Optional[datetime] = None
    
@dataclass
class UpdateFlightRequest:
    flight_code: str
    origin: str
    destination: str
    departure_time: datetime
    arrival_time: datetime

@dataclass
class UpdateFlightResponse(BaseResponse):
    flight_code: Optional[str] = None
    origin: Optional[str] = None
    destination: Optional[str] = None
    departure_time: Optional[datetime] = None
    arrival_time: Optional[datetime] = None

@dataclass
class GetFlightRequest:
    flight_code: str

@dataclass
class GetFlightResponse(BaseResponse):
    flight_code: str
    origin: str
    destination: str
    departure_time: datetime
    arrival_time: datetime

@dataclass
class ListFlightsResponse(BaseResponse):
    flights: List[Flight]
