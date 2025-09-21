from typing import Callable
from dependency_injector import containers, providers

from airline.services.passenger_service import PassengerService, DefaultPassengerService
from airline.repositories.passenger_repository import DjangoORMPassengerRepository, PassengerRepository

from airline.services.flight_service import FlightService, DefaultFlightService
from airline.repositories.flight_repository import DjangoORMFlightRepository, FlightRepository

from airline.services.booking_service import BookingService, DefaultBookingService
from airline.repositories.booking_repository import DjangoORMBookingRepository, BookingRepository

from airline.services.ticket_service import TicketService, DefaultTicketService
from airline.repositories.ticket_repository import DjangoORMTicketRepository, TicketRepository


class Container(containers.DeclarativeContainer):
    config = providers.Configuration()

    passenger_repository: Callable[[], PassengerRepository] = providers.Factory(
        DjangoORMPassengerRepository
    )
    passenger_service: Callable[[], PassengerService] = providers.Factory(
        DefaultPassengerService,
        repository=passenger_repository
    )

    flight_repository: Callable[[], FlightRepository] = providers.Factory(
        DjangoORMFlightRepository
    )
    flight_service: Callable[[], FlightService] = providers.Factory(
        DefaultFlightService,
        repository=flight_repository
    )

    booking_repository: Callable[[], BookingRepository] = providers.Factory(
        DjangoORMBookingRepository
    )
    booking_service: Callable[[], BookingService] = providers.Factory(
        DefaultBookingService,
        repository=booking_repository,
        flight_repository=flight_repository,
        passenger_repository=passenger_repository,
    )
    ticket_repository: Callable[[], TicketRepository] = providers.Factory(
        DjangoORMTicketRepository
    )
    ticket_service: Callable[[], TicketService] = providers.Factory(
        DefaultTicketService,
        repository=ticket_repository,
        booking_repository=booking_repository,
    )



container = Container()
