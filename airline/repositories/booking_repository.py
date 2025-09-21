"""
Booking Repository
Assumptions:
- Booking model has fields:
  id (UUID), booking_reference (unique), passenger (FK), flight (FK),
  cabin_class, status.
"""

from abc import ABCMeta, abstractmethod
from typing import List, Optional
from uuid import UUID
from airline.models import Booking, Passenger, Flight


class BookingRepository(metaclass=ABCMeta):
    @abstractmethod
    def create(self, booking: Booking) -> Booking:
        """Create a new booking in the database."""
        raise NotImplementedError
    
    @abstractmethod
    def update(self, booking_id: UUID, booking_to_update: Booking) -> Booking:
        """Update an existing booking in the database."""
        raise NotImplementedError
    
    @abstractmethod
    def get(self, pk: UUID) -> Optional[Booking]:
        """Retrieve a booking by its primary key (UUID)."""
        raise NotImplementedError
    
    @abstractmethod
    def get_by_reference(self, reference: str) -> Optional[Booking]:
        """Retrieve a booking by its booking reference."""
        raise NotImplementedError
    
    @abstractmethod
    def delete(self, booking: Booking) -> None:
        """Delete a booking from the database."""
        raise NotImplementedError
    
    @abstractmethod
    def list(self) -> List[Booking]:
        """List all bookings in the database."""
        raise NotImplementedError
    
    @abstractmethod
    def list_by_passenger(self, passenger: Passenger) -> List[Booking]:
        """List all bookings made by a specific passenger."""
        raise NotImplementedError
    
    @abstractmethod
    def list_by_flight(self, flight: Flight) -> List[Booking]:
        """List all bookings for a specific flight."""
        raise NotImplementedError
    
class DjangoORMBookingRepository(BookingRepository):
    def create(self, booking: Booking) -> Booking:
        booking.save()
        return booking

    def update(self, booking_id: UUID, booking_to_update: Booking) -> Booking:
        # Assumes booking_to_update already has changes applied
        booking_to_update.save()
        return booking_to_update

    def get(self, pk: UUID) -> Optional[Booking]:
        try:
            return Booking.objects.select_related("passenger", "flight").get(pk=pk)
        except Booking.DoesNotExist:
            return None

    def get_by_reference(self, reference: str) -> Optional[Booking]:
        try:
            return Booking.objects.select_related("passenger", "flight").get(booking_reference=reference)
        except Booking.DoesNotExist:
            return None

    def delete(self, booking: Booking) -> None:
        booking.delete()

    def list(self) -> List[Booking]:
        return list(Booking.objects.select_related("passenger", "flight").all())

    def list_by_passenger(self, passenger: Passenger) -> List[Booking]:
        return list(Booking.objects.select_related("flight").filter(passenger=passenger))

    def list_by_flight(self, flight: Flight) -> List[Booking]:
        return list(Booking.objects.select_related("passenger").filter(flight=flight))
   