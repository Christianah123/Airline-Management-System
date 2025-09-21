    
import datetime
from uuid import UUID
import uuid
from django.db import models
from django.contrib.auth.models import User


class Role(models.TextChoices):
    ADMIN = "A", "Admin"
    PASSENGER = "P", "Passenger"


class CabinClass(models.TextChoices):
    ECONOMY = "Y", "Economy"
    PREMIUM = "W", "Premium"
    BUSINESS = "J", "Business"
    FIRST = "F", "First"


class BaseModel(models.Model):
    id: UUID = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_by: str = models.CharField(max_length=100, null=True, blank=True)
    modified_by: str = models.CharField(max_length=100, null=True, blank=True)
    created_at: datetime = models.DateTimeField(auto_now_add=True)
    updated_at: datetime = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Passenger(BaseModel):
    name = models.CharField(max_length=50, null=False)
    address = models.CharField(max_length=255)
    passenger_nin = models.CharField(max_length=20, null=True, blank=True)
    gender = models.CharField(max_length=10)
    nationality = models.CharField(max_length=50)
    phone_number = models.CharField(max_length=15, unique=True)
    role = models.CharField(max_length=1, choices=Role.choices, default=Role.PASSENGER)
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.name} ({self.passenger_nin})"


class Flight(BaseModel):
    flight_code = models.CharField(max_length=10, unique=True)
    origin = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="flights")


    def __str__(self):
        return f"{self.flight_code} ({self.origin} → {self.destination})"


class Booking(BaseModel):
    flight = models.ForeignKey(Flight, on_delete=models.CASCADE, related_name="bookings")
    passenger = models.ForeignKey(Passenger, on_delete=models.CASCADE, related_name="bookings")
    booking_reference = models.CharField(max_length=30, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    date_to_travel = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=[("confirmed", "Confirmed"), ("canceled", "Canceled")],
        default="confirmed",
    )
    cabin_class = models.CharField(
        max_length=1,
        choices=CabinClass.choices,
        default=CabinClass.ECONOMY,
    )

    def __str__(self):
        return f"Booking {self.booking_reference} ({self.get_cabin_class_display()})"


class Ticket(BaseModel):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name="ticket")
    ticket_number = models.CharField(max_length=20, unique=True)
    issued_at = models.DateTimeField(auto_now_add=True)
    seat_number = models.CharField(max_length=5)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    ticket_status = models.CharField(
        max_length=20,
        choices=[("valid", "Valid"), ("used", "Used"), ("canceled", "Canceled")],
        default="valid",
    )

    def __str__(self):
        return f"Ticket {self.ticket_number} for {self.booking.passenger.name}"


class Cancellation(BaseModel):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name="cancellation")
    cancelled_at = models.DateTimeField(auto_now_add=True)
    reason = models.TextField()

    def __str__(self):
        return f"Cancellation for {self.booking.booking_reference}"