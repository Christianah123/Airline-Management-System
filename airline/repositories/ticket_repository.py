from abc import ABCMeta, abstractmethod
from typing import List, Optional
from uuid import UUID
import uuid
from airline.models import Ticket


class TicketRepository(metaclass=ABCMeta):
    """Abstract Ticket repository interface"""

    @abstractmethod
    def create_ticket(self, ticket: Ticket) -> Ticket:
        """Create a new ticket"""
        raise NotImplementedError

    @abstractmethod
    def update_ticket(self, ticket: Ticket) -> Ticket:
        """Update an existing ticket"""
        raise NotImplementedError

    @abstractmethod
    def get_ticket(self, pk: UUID) -> Optional[Ticket]:
        """Get a Ticket by primary key"""
        raise NotImplementedError

    @abstractmethod
    def get_by_ticket_number(self, ticket_number: str) -> Optional[Ticket]:
        """Get a Ticket by ticket number"""
        raise NotImplementedError

    @abstractmethod
    def delete_ticket(self, ticket: Ticket) -> None:
        """Delete a Ticket"""
        raise NotImplementedError

    @abstractmethod
    def list_tickets(self) -> List[Ticket]:
        """List all tickets"""
        raise NotImplementedError


class DjangoORMTicketRepository(TicketRepository):
    def create_ticket(self, ticket: Ticket) -> Ticket:
        ticket.save()
        return ticket

    def update_ticket(self, ticket: Ticket) -> Ticket:
        ticket.save()
        return ticket

    def get_ticket(self, ticket_id: uuid.UUID) -> Optional[Ticket]:
        try:
            return Ticket.objects.get(id=ticket_id)
        except Ticket.DoesNotExist:
            return None

    def get_by_ticket_number(self, ticket_number: str) -> Optional[Ticket]:
        try:
            return Ticket.objects.get(ticket_number=ticket_number)
        except Ticket.DoesNotExist:
            return None

    def delete_ticket(self, ticket: Ticket) -> None:
        ticket.delete()

    def list_tickets(self) -> List[Ticket]:
        return Ticket.objects.all()

    def list_by_passenger(self, passenger_id: uuid.UUID):
        return Ticket.objects.select_related("booking", "booking__passenger").filter(
            booking__passenger__id=passenger_id)
