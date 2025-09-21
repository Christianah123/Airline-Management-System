"""
Flight Repository
Assumptions:
- Flight model has fields: id (UUID), flight_code (unique), origin, destination,
  departure_time, arrival_time, user (FK to User).
"""

from abc import ABCMeta, abstractmethod
from typing import List, Optional
from uuid import UUID
from airline.models import Flight


class FlightRepository(metaclass=ABCMeta):
    @abstractmethod
    def create(self, flight: Flight) -> Flight:
        """Create a new flight in the database."""
        raise NotImplementedError
    
    @abstractmethod
    def update(self, flight_id: UUID, flight_to_update: Flight) -> Flight:
        """Update an existing flight in the database."""
        raise NotImplementedError

    @abstractmethod
    def get(self, pk: UUID) -> Optional[Flight]:
        """Get a flight by primary key."""
        raise NotImplementedError
    
    @abstractmethod
    def get_by_code(self, flight_code: str) -> Optional[Flight]:
        """Get a flight by its flight code."""
        raise NotImplementedError

    @abstractmethod
    def delete(self, flight: Flight) -> None:
        """Delete a flight from the database."""
        raise NotImplementedError
    
    @abstractmethod
    def list_flight(self) -> List[Flight]:
        """List all flights in the database."""
        raise NotImplementedError


class DjangoORMFlightRepository(FlightRepository):
    def create(self, flight: Flight) -> Flight:
        flight.save()
        return flight

    def update(self, flight_id: UUID, flight_to_update: Flight) -> Flight:
        flight_to_update.save(update_fields=["origin", "destination", "departure_time", "arrival_time"])
        return flight_to_update


    def get(self, pk: UUID) -> Optional[Flight]:
        try:
            return Flight.objects.get(pk=pk)
        except Flight.DoesNotExist:
            return None

    def get_by_code(self, flight_code: str) -> Optional[Flight]:
        try:
            return Flight.objects.get(flight_code=flight_code)
        except Flight.DoesNotExist:
            return None

    def delete(self, flight: Flight) -> None:
        flight.delete()

    def list_flight(self) -> List[Flight]:
        return list(Flight.objects.all())
