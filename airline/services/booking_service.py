from abc import ABCMeta, abstractmethod
from typing import Optional
import uuid
import random, string
from django.utils import timezone
from airline.models import Booking
from airline.repositories.booking_repository import BookingRepository
from airline.repositories.passenger_repository import PassengerRepository
from airline.repositories.flight_repository import FlightRepository
from airline.services.application_models.base import BaseResponse
from airline.services.application_models.booking import (
    CreateBookingRequest, CreateBookingResponse,
    UpdateBookingRequest, UpdateBookingResponse,
    GetBookingRequest, GetBookingResponse,
    ListBookingsResponse
)



def generate_booking_reference(length: int = 6) -> str:
    """Generate a random booking reference (e.g., AB12CD)."""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))


class BookingService(metaclass=ABCMeta):
    @abstractmethod
    def create_booking(self, request: CreateBookingRequest) -> CreateBookingResponse:
        """Create a booking"""
        raise NotImplementedError

    @abstractmethod
    def update_booking(self, request: UpdateBookingRequest) -> UpdateBookingResponse:
        """Update an existing booking"""
        raise NotImplementedError

    @abstractmethod
    def get_booking(self, request: GetBookingRequest) -> Optional[GetBookingResponse]:
        """Retrieve a booking by id or booking reference"""
        raise NotImplementedError

    @abstractmethod
    def delete_booking(self, booking_id: uuid.UUID) -> bool:
        """Delete a booking"""
        raise NotImplementedError

    @abstractmethod
    def list_bookings(self) -> ListBookingsResponse:
        """List all bookings"""
        raise NotImplementedError

class DefaultBookingService(BookingService):

    repository: BookingRepository
    passenger_repository: PassengerRepository
    flight_repository: FlightRepository

    def __init__(self, repository: BookingRepository, passenger_repository: PassengerRepository, flight_repository: FlightRepository):
        self.repository = repository
        self.passenger_repository = passenger_repository
        self.flight_repository = flight_repository

    def create_booking(self, request: CreateBookingRequest) -> CreateBookingResponse:
        passenger = self.passenger_repository.get_by_email(request.passenger_email)
        if not passenger:
            return BaseResponse(status=False, message="can not create booking, Passenger not found")

        flight = self.flight_repository.get_by_code(request.flight_code)
        if not flight:
            return BaseResponse(status=False, message="Flight not found")
        
        if flight.departure_time <= timezone.now():
            return BaseResponse(status=False, message="Cannot book a flight that has already departed")

   
        booking_reference = request.booking_reference or generate_booking_reference()
        while self.repository.get_by_reference(booking_reference):
            booking_reference = generate_booking_reference()


        booking = Booking()
        booking.id = uuid.uuid4()
        booking.booking_reference = booking_reference
        booking.price = request.price
        booking.date_to_travel = request.date_to_travel
        booking.cabin_class = request.cabin_class
        booking.passenger = passenger
        booking.flight = flight

        booking = self.repository.create(booking)


        return CreateBookingResponse(
            status=True,
            message="Booking created successfully",
            booking_reference=booking.booking_reference,
            passenger_email=booking.passenger.user.email,
            passenger_nin=passenger.passenger_nin,
            flight_code=flight.flight_code,
            price=booking.price,
            date_to_travel=booking.date_to_travel,
            cabin_class=booking.cabin_class
        )

    def update_booking(self, request: UpdateBookingRequest) -> UpdateBookingResponse:
        booking = self.repository.get(request.id)
        if not booking:
            return BaseResponse(status=False, message="Booking record not found")
        
        if hasattr(request, "passenger_nin") and request.passenger_nin:
            passenger = self.passenger_repository.get_by_passenger_nin(request.passenger_nin)
            if not passenger:
                return BaseResponse(status=False, message="Passenger not found")
            booking.passenger = passenger

        # update flight if provided
        if hasattr(request, "flight_code") and request.flight_code:
            flight = self.flight_repository.get_by_code(request.flight_code)
            if not flight:
                return BaseResponse(status=False, message="Flight not found")
            booking.flight = flight


        # if request.passenger_nin:
        #     passenger = self.passenger_repository.get_by_passenger_nin(request.passenger_nin)
        #     if not passenger:
        #         return BaseResponse(status=False, message="Passenger not found")
        #     booking.passenger = passenger

        # if request.flight_code:
        #     flight = self.flight_repository.get_by_code(request.flight_code)
        #     if not flight:
        #         return BaseResponse(status=False, message="Flight not found")
        #     booking.flight = flight

        booking.price = request.price or booking.price
        booking.date_to_travel = request.date_to_travel or booking.date_to_travel
        booking.cabin_class = request.cabin_class or booking.cabin_class

        booking = self.repository.update(booking.id, booking)

        return UpdateBookingResponse(
            status=True,
            message="Booking updated successfully",
            booking_reference=booking.booking_reference,
            passenger_nin=booking.passenger.passenger_nin,
            flight_code=booking.flight.flight_code,
            price=booking.price,
            date_to_travel=booking.date_to_travel,
            cabin_class=booking.cabin_class,
            booking_id=booking.id
        )

    def get_booking(self, request: GetBookingRequest) -> Optional[GetBookingResponse]:
        booking = None
        if hasattr(request, "id") and request.id:
            booking = self.repository.get(request.id)
            
        elif request.booking_reference:
            booking = self.repository.get_by_reference(request.booking_reference)

        if not booking:
            return BaseResponse(status=False, message="Booking not found")

        return GetBookingResponse(
            status=True,
            message="Booking retrieved successfully",
            booking_id=booking.id,
            booking_reference=booking.booking_reference,
            passenger_nin=booking.passenger.passenger_nin,
            flight_code=booking.flight.flight_code,
            price=booking.price,
            date_to_travel=booking.date_to_travel,
            cabin_class=booking.cabin_class
        )

    def delete_booking(self, booking_id: uuid.UUID) -> bool:
        booking = self.repository.get(booking_id)
        if booking:
            self.repository.delete(booking)
            return True
        return False

    def list_bookings(self) -> ListBookingsResponse:
        bookings = self.repository.list()
        return ListBookingsResponse(
            status=True,
            message="Bookings retrieved successfully",
            bookings=[
                {
                    "booking_id": b.id,
                    "booking_reference": b.booking_reference,
                    "passenger_nin": b.passenger.passenger_nin,
                    "flight_code": b.flight.flight_code,
                    "price": b.price,
                    "date_to_travel": b.date_to_travel,
                    "cabin_class": b.cabin_class
                }
                for b in bookings
            ]
        )
    def list_bookings_by_passenger(self, passenger_id: uuid.UUID) -> ListBookingsResponse:
        bookings = self.repository.list_by_passenger(passenger_id)
        return ListBookingsResponse(
            status=True,
            message="Bookings retrieved successfully",
            bookings=bookings,
        )
      
