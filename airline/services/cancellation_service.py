from abc import ABCMeta, abstractmethod
from typing import Optional
import uuid
from datetime import datetime

from airline.models import Cancellation
from airline.repositories.cancellation_repository import CancellationRepository
from airline.repositories.booking_repository import BookingRepository
from airline.services.application_models.base import BaseResponse
from airline.services.application_models.cancellation import (
    CreateCancellationRequest, CreateCancellationResponse,
    UpdateCancellationRequest, UpdateCancellationResponse,
    GetCancellationRequest, GetCancellationResponse,
    ListCancellationsResponse
)


class CancellationService(metaclass=ABCMeta):
    """Abstract Cancellation service interface"""

    @abstractmethod
    def create_cancellation(self, request: CreateCancellationRequest) -> CreateCancellationResponse:
        """Create a new cancellation"""
        raise NotImplementedError

    @abstractmethod
    def update_cancellation(self, request: UpdateCancellationRequest) -> UpdateCancellationResponse:
        """Update an existing cancellation"""
        raise NotImplementedError

class DefaultCancellationService(CancellationService):
    repository: CancellationRepository
    booking_repository: BookingRepository

    def __init__(self, repository: CancellationRepository, booking_repository: BookingRepository):
        self.repository = repository
        self.booking_repository = booking_repository

    def create_cancellation(self, request: CreateCancellationRequest) -> CreateCancellationResponse:
        booking = self.booking_repository.get(request.booking_id)
        if not booking:
            return BaseResponse(
                status=False,
                message="Booking not found for cancellation"
            )

        existing = self.repository.get_by_booking(request.booking_id)
        if existing:
            return BaseResponse(
                status=False,
                message="This booking has already been cancelled"
            )

        cancellation = Cancellation()
        cancellation.id = uuid.uuid4()
        cancellation.reason = request.reason
        cancellation.booking = booking

        cancellation = self.repository.create(cancellation)
        return CreateCancellationResponse(
            status=True,
            message="Cancellation created successfully",
            cancellation_id=cancellation.id,
            booking_id=cancellation.booking.id,
            reason=cancellation.reason,
            cancelled_at=cancellation.cancelled_at
        )

    def update_cancellation(self, request: UpdateCancellationRequest) -> UpdateCancellationResponse:
        cancellation = self.repository.get(request.id)
        if not cancellation:
            return BaseResponse(
                status=False,
                message="Cancellation record not found"
            )

        cancellation.reason = request.reason or cancellation.reason
        cancellation = self.repository.update(cancellation.id, cancellation)

        return UpdateCancellationResponse(
            status=True,
            message="Cancellation updated successfully",
            cancellation_id=cancellation.id,
            booking_id=cancellation.booking.id,
            reason=cancellation.reason,
            cancelled_at=cancellation.cancelled_at
        )

    def get_cancellation(self, request: GetCancellationRequest) -> Optional[GetCancellationResponse]:
        cancellation = None
        if request.id:
            cancellation = self.repository.get(request.id)
        elif request.booking_id:
            cancellation = self.repository.get_by_booking(request.booking_id)

        if not cancellation:
            return BaseResponse(
                status=False,
                message="Cancellation not found"
            )

        return GetCancellationResponse(
            status=True,
            message="Cancellation retrieved successfully",
            cancellation_id=cancellation.id,
            booking_id=cancellation.booking.id,
            reason=cancellation.reason,
            cancelled_at=cancellation.cancelled_at
        )

    def delete_cancellation(self, cancellation_id: uuid.UUID):
        cancellation = self.repository.get(cancellation_id)
        if cancellation:
            try:
                self.repository.delete(cancellation)
                return True
            except Exception as e:
                return f"Error deleting cancellation: {str(e)}"
        return "Cancellation not found"

    def list_cancellations(self) -> ListCancellationsResponse:
        cancellations = self.repository.list()
        return ListCancellationsResponse(
            status=True,
            message="Cancellations retrieved successfully",
            cancellations=list(cancellations)
        )
