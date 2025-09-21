from abc import ABCMeta, abstractmethod
from typing import List, Optional
from uuid import UUID

from django.db import IntegrityError

from airline.models import Passenger


class PassengerRepository(metaclass=ABCMeta):
    @abstractmethod
    def create_passenger(self, passenger: Passenger) -> Passenger:
        """Create a new passenger in the database."""
        raise NotImplementedError

    @abstractmethod
    def update_passenger(self, passenger_id: UUID, passenger_to_update: Passenger) -> Passenger:
        """Update a passenger record"""
        raise NotImplementedError
    
    @abstractmethod
    def get_passenger(self, pk: UUID) -> Optional[Passenger]:
        """Get a passenger by PK"""
        raise NotImplementedError

    @abstractmethod
    def get_by_passenger_nin(self, passenger_nin: str) -> Optional[Passenger]:
        """Get a passenger by NIN"""
        raise NotImplementedError
    
    @abstractmethod
    def get_by_email(self, email: str)-> Optional[Passenger]:
        """Get by a passenger by email"""
        raise NotImplementedError

    @abstractmethod
    def delete_passenger(self, passenger: Passenger) -> None:
        """Delete a passenger by PK"""
        raise NotImplementedError

    @abstractmethod
    def list_passengers(self) -> List[Passenger]:
        """List all passengers"""
        raise NotImplementedError
    
class DjangoORMPassengerRepository(PassengerRepository):
    def create_passenger(self, passenger: Passenger) -> Passenger:
        try:
            passenger.user.save()
            passenger.save()
            return passenger
        except IntegrityError as e:
            raise ValueError(f"Passenger already exists: {str(e)}")

    def get_passenger(self, pk: UUID) -> Optional[Passenger]:
        try:
            return Passenger.objects.select_related("user").get(pk=pk)
        except Exception:
            return None

    def get_by_passenger_nin(self, passenger_nin: str) -> Optional[Passenger]:
        try:
            return Passenger.objects.get(passenger_nin=passenger_nin)
        except Passenger.DoesNotExist:
            return None
        
    def save(self, passenger: Passenger):
        if passenger.user:
            passenger.user.save()  
        passenger.save()
        return passenger
    
    def update_passenger(self, passenger_id: UUID, passenger_to_update: Passenger) -> Passenger | None:
        passenger = self.get_passenger(passenger_id)
        if not passenger:
            return None

        # Copy updated fields from passenger_data
        passenger.name = passenger_to_update.name
        passenger.gender = passenger_to_update.gender
        passenger.phone_number = passenger_to_update.phone_number
        passenger.address = passenger_to_update.address
        passenger.user.username = passenger_to_update.user.username
        passenger.user.email = passenger_to_update.user.email


        # Save passenger (automatically saves user too)
        return self.save(passenger)

    def get_by_email(self, email: str) -> Optional[Passenger]:
        try:
            return Passenger.objects.select_related("user").get(user__email=email)
        except Passenger.DoesNotExist:
            return None

    def delete_passenger(self, passenger: Passenger):
        return Passenger.objects.filter(pk=passenger.pk).delete()

    def list_passengers(self) -> List[Passenger]:
        return Passenger.objects.select_related("user").all()