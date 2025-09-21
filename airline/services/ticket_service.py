from abc import ABCMeta, abstractmethod
from typing import Optional
import uuid
from datetime import datetime

from airline.models import Ticket
from airline.repositories.ticket_repository import TicketRepository
from airline.repositories.booking_repository import BookingRepository
from airline.services.application_models.base import BaseResponse
from airline.services.application_models.ticket import (
    CreateTicketRequest, CreateTicketResponse,
    UpdateTicketRequest, UpdateTicketResponse,
    GetTicketRequest, GetTicketResponse,
    ListTicketsResponse
)


class TicketService(metaclass=ABCMeta):
    """Abstract Ticket service interface"""

    @abstractmethod
    def create_ticket(self, request: CreateTicketRequest) -> CreateTicketResponse:
        raise NotImplementedError

    @abstractmethod
    def update_ticket(self, request: UpdateTicketRequest) -> UpdateTicketResponse:
        raise NotImplementedError

    @abstractmethod
    def get_ticket(self, request: GetTicketRequest) -> Optional[GetTicketResponse]:
        raise NotImplementedError

    @abstractmethod
    def delete_ticket(self, ticket_id: uuid.UUID) -> BaseResponse:
        raise NotImplementedError

    @abstractmethod
    def list_tickets(self) -> ListTicketsResponse:
        raise NotImplementedError


class DefaultTicketService(TicketService):
    """Default implementation of TicketService"""

    repository: TicketRepository
    booking_repository: BookingRepository

    def __init__(self, repository: TicketRepository, booking_repository: BookingRepository):
        self.repository = repository
        self.booking_repository = booking_repository

    def create_ticket(self, request: CreateTicketRequest) -> CreateTicketResponse:
        if request.ticket_number and self.repository.get_by_ticket_number(request.ticket_number):
            return CreateTicketResponse(
                status=False,
                message=f"Ticket {request.ticket_number} already exists",
                ticket_number=request.ticket_number,
                booking_id=None,
                issued_at=None,
                seat_number=None,
                price=None,
                ticket_status=None,
            )

        # Validate booking
        booking = None
        if request.booking_id:
            booking = self.booking_repository.get(request.booking_id)
        if not booking and getattr(request, "booking_reference", None):
            booking = self.booking_repository.get_by_reference(request.booking_reference)

        if not booking:
            return CreateTicketResponse(
                status=False,
                message="Booking not found",
                ticket_number=None,
                booking_id=None,
                issued_at=None,
                seat_number=None,
                price=None,
                ticket_status=None,
            )
            
        existing_ticket = self.repository.get_ticket(booking.id)
        if existing_ticket:
            return CreateTicketResponse(
                status=False,
                message=f"Ticket already exists for booking {booking.booking_reference}"
            )
        # Generate ticket number if missing
        ticket_number = request.ticket_number or f"TKT-{uuid.uuid4().hex[:8].upper()}"
        if request.price is not None:
            try:
                price_value = float(request.price)
                if price_value < 0:
                    return CreateTicketResponse(status=False, message="Price cannot be negative", 
                                                ticket_number=None, booking_id=None, issued_at=None, seat_number=None, price=None, ticket_status=None)
            except (ValueError, TypeError):
                return CreateTicketResponse(status=False, message="Invalid price format", ticket_number=None, booking_id=None, issued_at=None, seat_number=None, price=None, ticket_status=None)

        # Build and save ticket
        ticket = Ticket(
            id=uuid.uuid4(),
            ticket_number=ticket_number,
            booking=booking,
            seat_number=request.seat_number,
            price=request.price,
            ticket_status=request.ticket_status,
            issued_at=datetime.utcnow(),
        )
        ticket = self.repository.create_ticket(ticket)

        # Build proper response
        return CreateTicketResponse(
            status=True,
            message="Ticket created successfully",
            ticket_number=ticket.ticket_number,
            booking_id=str(ticket.booking.id),
            issued_at=ticket.issued_at,
            seat_number=ticket.seat_number,
            price=ticket.price,
            ticket_status=ticket.ticket_status,
        )

    def update_ticket(self, request: UpdateTicketRequest) -> UpdateTicketResponse:
        ticket = self.repository.get_by_ticket_number(request.ticket_number)
        if not ticket:
            return UpdateTicketResponse(
                status=False,
                message="Ticket not found"
            )

        # Update fields safely
        if request.seat_number:
            ticket.seat_number = request.seat_number
        if request.price is not None:
            if request.price < 0:
                return UpdateTicketResponse(
                    status=False,
                    message="Price cannot be negative"
                )
            ticket.price = request.price
        if request.ticket_status:
            ticket.ticket_status = request.ticket_status

        ticket = self.repository.update_ticket(ticket)

        return UpdateTicketResponse(
            status=True,
            message="Ticket updated successfully",
            ticket_number=ticket.ticket_number,
            seat_number=ticket.seat_number,
            price=ticket.price,
            ticket_status=ticket.ticket_status,
        )

    def get_ticket(self, request: GetTicketRequest) -> Optional[GetTicketResponse]:
        ticket = self.repository.get_by_ticket_number(request.ticket_number)
        if not ticket:
            return GetTicketResponse(
                status=False,
                message="Ticket not found"
            )

        return GetTicketResponse(
            status=True,
            message="Ticket retrieved successfully",
            ticket_number=ticket.ticket_number,
            booking_id=str(ticket.booking.id),
            issued_at=ticket.issued_at,
            seat_number=ticket.seat_number,
            price=ticket.price,
            ticket_status=ticket.ticket_status,
        )

    def delete_ticket(self, ticket_id: uuid.UUID) -> BaseResponse:
        ticket = self.repository.get_ticket(ticket_id)
        if not ticket:
            return BaseResponse(
                status=False,
                message="Ticket not found"
            )

        self.repository.delete_ticket(ticket)
        return BaseResponse(
            status=True,
            message="Ticket deleted successfully"
        )
        
    def get_by_ticket_number(self, ticket_number: str) -> Optional[Ticket]:
        return self.repository.get_by_ticket_number(ticket_number)

    def list_tickets(self) -> ListTicketsResponse:
        tickets = self.repository.list_tickets()
        # Ensure response is serializable (map to DTO if needed)
        ticket_list = [
            {
                "ticket_number": t.ticket_number,
                "booking_id": str(t.booking.id),
                "issued_at": t.issued_at,
                "seat_number": t.seat_number,
                "price": t.price,
                "ticket_status": t.ticket_status,
                "booking": {
                "id": str(t.booking.id),
                "booking_reference": t.booking.booking_reference,
                "passenger": {
                    "id": t.booking.passenger.id,
                    "name": getattr(t.booking.passenger, 'name', ''),
                    # Add other passenger fields you need
                }
            }
        }
            for t in tickets
        ]

        return ListTicketsResponse(
            status=True,
            message="Tickets retrieved successfully",
            tickets=ticket_list,
        )

    def list_tickets_by_passenger(self, passenger_id: uuid.UUID) -> ListTicketsResponse:
        tickets = self.repository.list_by_passenger(passenger_id)
        ticket_list = [
            {
                "ticket_number": t.ticket_number,
                "booking_id": str(t.booking.id),
                "issued_at": t.issued_at,
                "seat_number": t.seat_number,
                "price": t.price,
                "ticket_status": t.ticket_status,
                "booking": {
                    "id": str(t.booking.id),
                    "booking_reference": t.booking.booking_reference,
                    "passenger": {
                        "id": t.booking.passenger.id,
                    }
                }
            }
            for t in tickets
        ]
        
        return ListTicketsResponse(
            status=True,
            message="Passenger tickets retrieved successfully",
            tickets=ticket_list,
        )
