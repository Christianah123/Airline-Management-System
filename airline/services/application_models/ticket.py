from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime

from airline.models import Ticket
from airline.services.application_models.base import BaseResponse


@dataclass
class CreateTicketRequest:
    ticket_status: str = "valid"
    booking_id:  Optional[str] = None
    ticket_number: Optional[str] = None
    seat_number: Optional[str] = None
    booking_reference:  Optional[str] = None
    price: Optional[float] = None
  


@dataclass
class CreateTicketResponse(BaseResponse):
    ticket_number: str
    booking_id: str
    issued_at: datetime
    seat_number: str
    price: float
    ticket_status: str


@dataclass
class UpdateTicketRequest:
    ticket_number: str
    seat_number: str = None
    price: float = None
    ticket_status: str = None     


@dataclass
class UpdateTicketResponse(BaseResponse):
    ticket_number: str
    seat_number: str
    price: float
    ticket_status: str

@dataclass
class GetTicketRequest:
    ticket_number: str


@dataclass
class GetTicketResponse(BaseResponse):
    ticket_number: str
    booking_id: str
    issued_at: datetime
    seat_number: str
    price: float
    ticket_status: str

@dataclass
class ListTicketsResponse(BaseResponse):
    tickets: List[Ticket]
