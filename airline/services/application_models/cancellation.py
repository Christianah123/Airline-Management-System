from dataclasses import dataclass
from typing import List

from airline.models import Cancellation
from airline.services.application_models.base import BaseResponse

@dataclass
class CreateCancellationRequest:
    booking_id: str
    cancelled_at: str   
    reason: str

@dataclass
class CreateCancellationResponse(BaseResponse):
    booking_id: str
    cancelled_at: str
    reason: str

@dataclass
class UpdateCancellationRequest:
    reason: str

@dataclass
class UpdateCancellationResponse(BaseResponse):
    booking_id: str
    cancelled_at: str
    reason: str

@dataclass
class GetCancellationRequest:
    booking_id: str

@dataclass
class GetCancellationResponse(BaseResponse):
    booking_id: str
    cancelled_at: str
    reason: str

@dataclass
class ListCancellationsResponse(BaseResponse):
    cancellations: List[Cancellation]