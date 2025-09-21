import uuid
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from airline.service_provider import container
from airline.services.application_models.booking import (
    CreateBookingRequest,
    UpdateBookingRequest,
    GetBookingRequest,
)


@login_required
def booking_create(request, flight_id: uuid.UUID):
    """
    Create a new booking using the service.
    """
    flight = container.flight_repository().get(flight_id)
    if request.method == "POST":
        booking_reference = request.POST.get("booking_reference", "").strip()
        email = request.POST.get("email", "").strip()
        flight_code = request.POST.get("flight_code", "").strip()
        price = request.POST.get("price", "").strip()
        date_to_travel = request.POST.get("date_to_travel", "").strip()
        cabin_class = request.POST.get("cabin_class", "").strip()

        response = container.booking_service().create_booking(
            CreateBookingRequest(
                booking_reference=booking_reference or None,
                passenger_email=email,
                flight_code=flight_code,
                price=price,
                date_to_travel=date_to_travel,
                cabin_class=cabin_class,
                passenger_nin=None,  # Assuming passenger_nin is optional or handled differently
            )
        )

        if response.status:
            return redirect("ticket_create", booking_reference=response.booking_reference)

        return render(
            request,
            "booking/create_booking.html",
            {
                "is_successful": response.status,
                "message": response.message,
            },
        )
    flight = container.flight_repository().get(pk=request.GET.get("flight_id"))
    return render(
        request,
        "booking/create_booking.html",
        {"is_successful": True, "flight": flight},
    )


@login_required
def booking_list(request):
    """
    List all bookings with optional search query.
    """
    query = request.GET.get("q")
    response = container.booking_service().list_bookings()
    bookings = response.bookings if response.status else []

    if query:
        query = query.lower()
        bookings = [
            b for b in bookings
            if query in b.booking_reference.lower()
            or query in str(b.passenger_nin).lower()
            or query in str(b.flight_code).lower()
            or query in b.cabin_class.lower()
        ]

    return render(
        request,
        "booking/list_booking.html",
        {"bookings": bookings, "is_successful": response.status},
    )


@login_required
def booking_detail(request, booking_reference:str, booking_id: uuid.UUID):
    response = container.booking_service().get_booking(
        GetBookingRequest(booking_reference=booking_reference, id=booking_id)
    )

    if not response.status:
        return render(request, "airline/error.html", {"message": response.message})

    return render(
        request,
        "booking/booking_details.html",
        {
            "booking": response,
            "is_successful": response.status,
            "message": response.message,
        },
    )


@login_required
def booking_update(request, booking_id: uuid.UUID):
    """
    Update booking details by UUID using the service.
    """
    booking = container.booking_service().get_booking(
        GetBookingRequest(id=booking_id)
    )

    if not booking.status:
        return render(request, "airline/error.html", {"message": booking.message})

    if request.method == "POST":
        price = request.POST.get("price", "")
        date_to_travel = request.POST.get("date_to_travel", "")
        cabin_class = request.POST.get("cabin_class", "")

        response = container.booking_service().update_booking(
            UpdateBookingRequest(
                price=price,
                date_to_travel=date_to_travel,
                cabin_class=cabin_class,
            )
        )

        if response.status:
            return redirect("booking_list")

        return render(
            request,
            "booking/update_booking.html",
            {
                "booking": booking,
                "is_successful": response.status,
                "message": response.message,
            },
        )

    return render(
        request,
        "booking/update_booking.html",
        {"booking": booking, "is_successful": True},
    )

@login_required
def my_bookings(request):
    user = request.user
    passenger = getattr(user, "passenger", None)
    if passenger:
        bookings = passenger.bookings.all()
    else:
        bookings = []  # user is not a passenger
    return render(request, "booking/my_booking.html", {"bookings": bookings})
    

@login_required
def booking_delete(request, booking_id: uuid.UUID):
    """
    Delete booking by UUID using the service.
    """
    success = container.booking_service().delete_booking(booking_id)

    if not success:
        return render(
            request,
            "airline/error.html",
            {"message": "Unable to delete booking."},
        )
    return redirect("booking_list")
