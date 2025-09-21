from abc import ABCMeta, abstractmethod
from typing import Optional
import uuid

from airline.services.application_models.flight import (
    CreateFlightRequest, CreateFlightResponse,
    UpdateFlightRequest, UpdateFlightResponse,
    GetFlightRequest, GetFlightResponse,
    ListFlightsResponse
)
from airline.repositories.flight_repository import FlightRepository
from airline.services.application_models.base import BaseResponse
from django.contrib.auth.models import User

from airline.models import Flight, Role


class FlightService(metaclass=ABCMeta):
    """Abstract Flight service interface"""

    @abstractmethod
    def create_flight(self, request: CreateFlightRequest) -> CreateFlightResponse:
        """Create a new flight"""
        raise NotImplementedError

    @abstractmethod
    def update_flight(self, request: UpdateFlightRequest) -> UpdateFlightResponse:
        """Update an existing flight"""
        raise NotImplementedError

    @abstractmethod
    def get_flight(self, request: GetFlightRequest) -> Optional[GetFlightResponse]:
        """Retrieve a flight by ID or code"""
        raise NotImplementedError

    @abstractmethod
    def delete_flight(self, flight_id: uuid.UUID, user: User) -> BaseResponse:
        """Delete a flight by ID (only by its owner admin)"""
        raise NotImplementedError

    @abstractmethod
    def list_flights(self) -> ListFlightsResponse:
        """List all flights"""
        raise NotImplementedError


class DefaultFlightService(FlightService):
    repository: FlightRepository

    def __init__(self, repository: FlightRepository):
        self.repository = repository

    def _is_admin(self, user: User) -> bool:
        """Helper to check if user is admin"""
        return hasattr(user, "passenger") and user.passenger.role == Role.ADMIN

    def create_flight(self, request: CreateFlightRequest, user: User) -> CreateFlightResponse:
        # if not self._is_admin(user):
        #     return CreateFlightResponse(status=False, message="Only admins can create flights")

        if self.repository.get_by_code(request.flight_code):
            return CreateFlightResponse(
                status=False,
                message=f"Flight with code {request.flight_code} already exists"
            )

        flight = Flight(
            id=uuid.uuid4(),
            flight_code=request.flight_code,
            origin=request.origin,
            destination=request.destination,
            departure_time=request.departure_time,
            arrival_time=request.arrival_time,
            user=user, 
        )
        flight = self.repository.create(flight)
        return CreateFlightResponse(
            status=True,
            message="Flight created successfully",
            flight_code=flight.flight_code,
            origin=flight.origin,
            destination=flight.destination,
            departure_time=flight.departure_time,
            arrival_time=flight.arrival_time
        )

    def update_flight(self, request: UpdateFlightRequest, user: User) -> UpdateFlightResponse:
        flight = self.repository.get_by_code(request.flight_code)
        if not flight:
            return UpdateFlightResponse(status=False, message="Flight not found")

        if not self._is_admin(user):
            return UpdateFlightResponse(status=False, message="Permission denied")

        flight.origin = request.origin
        flight.destination = request.destination
        flight.departure_time = request.departure_time
        flight.arrival_time = request.arrival_time

        flight = self.repository.update(flight.id, flight)
        return UpdateFlightResponse(
            status=True,
            message="Flight updated successfully",
            flight_code=flight.flight_code,
            origin=flight.origin,
            destination=flight.destination,
            departure_time=flight.departure_time,
            arrival_time=flight.arrival_time
        )

    def get_flight(self, request: GetFlightRequest) -> Optional[GetFlightResponse]:
        flight = None
        if request.flight_code:
            flight = self.repository.get_by_code(request.flight_code)
        elif request.id:
            flight = self.repository.get(request.id)

        if not flight:
            return GetFlightResponse(status=False, message="Flight not found")

        return GetFlightResponse(
            status=True,
            message="Flight retrieved successfully",
            flight_code=flight.flight_code,
            origin=flight.origin,
            destination=flight.destination,
            departure_time=flight.departure_time,
            arrival_time=flight.arrival_time
        )

    def delete_flight(self, flight_id: uuid.UUID, user: User) -> BaseResponse:
        flight = self.repository.get(flight_id)
        if not flight:
            return BaseResponse(status=False, message="Flight not found")

        if not self._is_admin(user):
            return BaseResponse(status=False, message="Permission denied")

        self.repository.delete(flight)
        return BaseResponse(status=True, message="Flight deleted successfully")

    def list_flights(self) -> ListFlightsResponse:
        flights = self.repository.list()
        return ListFlightsResponse(
            status=True,
            message="Flights retrieved successfully",
            flights=list(flights)
        )
