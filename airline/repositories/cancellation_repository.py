"""
Cancellation Repository
Assumptions:
- Cancellation model has fields:
  id (UUID), booking (FK), reason, cancelled_at.
"""

from abc import ABCMeta, abstractmethod
from typing import List, Optional
from uuid import UUID
from airline.models import Cancellation, Booking


class CancellationRepository(metaclass=ABCMeta):
    @abstractmethod
    def create(self, cancellation: Cancellation) -> Cancellation:
        """Create a new cancellation record in the database."""
        raise NotImplementedError

    @abstractmethod
    def update(self, cancellation_id: UUID, cancellation_to_update: Cancellation) -> Cancellation:
        """Update an existing cancellation record in the database."""
        raise NotImplementedError

    @abstractmethod
    def get(self, pk: UUID) -> Optional[Cancellation]:
        """Retrieve a cancellation by its primary key (UUID)."""
        raise NotImplementedError

    @abstractmethod
    def get_by_booking(self, booking_id: UUID) -> Optional[Cancellation]:
        """Retrieve the cancellation record linked to a specific booking."""
        raise NotImplementedError

    @abstractmethod
    def delete(self, cancellation: Cancellation) -> None:
        """Delete a cancellation record from the database."""
        raise NotImplementedError

    @abstractmethod
    def list(self) -> List[Cancellation]:
        """List all cancellations in the database."""
        raise NotImplementedError

    @abstractmethod
    def list_by_reason(self, reason: str) -> List[Cancellation]:
        """List all cancellations filtered by reason (e.g. 'Medical', 'Weather')."""
        raise NotImplementedError

    @abstractmethod
    def list_by_booking(self, booking: Booking) -> List[Cancellation]:
        """List all cancellations for a specific booking (edge case: multiple cancellations)."""
        raise NotImplementedError


class DjangoORMCancellationRepository(CancellationRepository):
    def create(self, cancellation: Cancellation) -> Cancellation:
        cancellation.save()
        return cancellation

    def update(self, cancellation_id: UUID, cancellation_to_update: Cancellation) -> Cancellation:
        cancellation_to_update.save()
        return cancellation_to_update

    def get(self, pk: UUID) -> Optional[Cancellation]:
        try:
            return Cancellation.objects.select_related("booking").get(pk=pk)
        except Cancellation.DoesNotExist:
            return None

    def get_by_booking(self, booking_id: UUID) -> Optional[Cancellation]:
        try:
            return Cancellation.objects.select_related("booking").get(booking_id=booking_id)
        except Cancellation.DoesNotExist:
            return None

    def delete(self, cancellation: Cancellation) -> None:
        cancellation.delete()

    def list(self) -> List[Cancellation]:
        return list(Cancellation.objects.select_related("booking").all())

    def list_by_reason(self, reason: str) -> List[Cancellation]:
        return list(Cancellation.objects.select_related("booking").filter(reason=reason))

    def list_by_booking(self, booking: Booking) -> List[Cancellation]:
        return list(Cancellation.objects.filter(booking=booking))
