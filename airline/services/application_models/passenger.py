from dataclasses import dataclass, field
from typing import List, Optional

from airline.models import Passenger
from airline.services.application_models.base import BaseResponse

@dataclass
class CreatePassengerRequest:
    name: str
    password: str
    confirm_password: str
    username: str
    gender: str
    email: str
    phone_number: str
    address: str = ""
    nationality: str = ""
    passenger_nin: str = ""
    

@dataclass
class CreatePassengerResponse(BaseResponse):
    name: str
    username: str
    gender: str
    phone_number: str
    address: str
    email: str
    passenger_nin: str
    nationality: str

@dataclass
class UpdatePassengerRequest:
    name: str
    username: str
    gender: str
    phone_number: str
    address: Optional[str] = ""
    email: Optional[str] = ""

@dataclass
class UpdatePassengerResponse(BaseResponse):
    name: str
    username: str
    gender: str
    phone_number: str
    address: str
    email: str

@dataclass
class GetPassengerRequest:
    email: str
    passenger_nin: str

@dataclass
class GetPassengerResponse(BaseResponse):
    email: str
    passenger_nin: str

@dataclass
class ListPassengersResponse(BaseResponse):
    passengers: List[Passenger]

@dataclass
class ListCabinClassesResponse(BaseResponse):
    cabin_classes: List[str]
