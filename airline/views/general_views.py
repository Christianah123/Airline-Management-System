import uuid
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.shortcuts import render, redirect
from django.http import HttpRequest
from django.views import View

from airline.service_provider import container
from airline.services.application_models.passenger import CreatePassengerRequest


def index(request: HttpRequest):
    context = {"title": "Home"}
    return render(request, "index.html", context)


@login_required
def dashboard(request):
    user = request.user

    if user.is_superuser or user.is_staff:
        # Use repositories instead of direct ORM
        flight_repo = container.flight_repository()
        booking_repo = container.booking_repository()
        ticket_repo = container.ticket_repository()
        passenger_repo = container.passenger_repository()

        total_flights = len(flight_repo.list_flight())
        total_bookings = len(booking_repo.list())
        total_tickets = len(ticket_repo.list_tickets())
        total_passengers = len(passenger_repo.list_passengers())

        # For recent items (show last 5 for example)
        recent_tickets = ticket_repo.list_tickets()[:5]
        recent_cancellations = [
            t for t in recent_tickets if t.ticket_status.lower() in ["cancelled", "canceled"]
        ]

        return render(request, "dashboard.html", {
            "user": user,
            "total_flight": total_flights,
            "total_booking": total_bookings,
            "total_ticket": total_tickets,
            "total_passenger": total_passengers,
            "recent_tickets": recent_tickets,
            "recent_cancellations": recent_cancellations,
        })

    else:
        passenger = getattr(user, "passenger", None)
        if not passenger:
            return render(request, "airline/error.html", {"message": "No passenger profile found."})
        booking_repo = container.booking_repository()
        ticket_repo = container.ticket_repository()

        # Use your repo methods that filter in the DB
        passenger_bookings = booking_repo.list_by_passenger(passenger.id)
        passenger_tickets = ticket_repo.list_by_passenger(passenger.id)

        return render(request, "passenger_dashboard.html", {
            "user": user,
            "passenger": passenger,
            "total_booking": len(passenger_bookings),
            "total_ticket": len(passenger_tickets),
            "bookings": passenger_bookings,
            "tickets": passenger_tickets,
        })



def signup(request: HttpRequest):
    """
    Handle user signup without a separate form.
    """
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        full_name = request.POST.get("full_name", "").strip()
        phone_number = request.POST.get("phone_number", "").strip()
        gender = request.POST.get("gender", "").strip()
        password = request.POST.get("password", "")
        email = request.POST.get("email", "").strip()
        confirm_password = request.POST.get("confirm_password", "")

        # Basic validations
        if not username or not full_name or not password or not confirm_password:
            messages.error(request, "Please fill in all required fields.")
            return render(request, "signup.html", {"airline_name": "AeroLux Airlines"})

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, "signup.html", {"airline_name": "AeroLux Airlines"})

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, "signup.html", {"airline_name": "AeroLux Airlines"})

        response = container.passenger_service().create_passenger(
            CreatePassengerRequest(
                email=email,
                name=full_name,
                phone_number=phone_number,
                gender=gender,
                username=username,
                password=password,
                confirm_password=confirm_password, 
            )
        )
        print(response.status, response.message)
        if not response.status:
            messages.error(request, response.message)
            return render(request, "signup.html", {"airline_name": "AeroLux Airlines"})

        # Auto-login new user
        user = User.objects.get(username=username)
        login(request, user)
        messages.success(request, "Account created successfully! Welcome.")
        return redirect("dashboard")

    # GET request
    return render(request, "signup.html", {"airline_name": "AeroLux Airlines"})


class CustomLoginView(View):
    template_name = "login.html"

    def get(self, request):
        next_url = request.GET.get("next")
        context = {"airline_name": "AeroLux Airlines"}
        if next_url:
            context["next_url"] = next_url
        return render(request, self.template_name, context)

    def post(self, request):
        username = request.POST.get("username")
        password = request.POST.get("password")
        next_url = request.POST.get("next")

        user = authenticate(username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            if not next_url or next_url == "None":
                return redirect("dashboard")
            return redirect(next_url)

        messages.error(request, "Username or password incorrect")
        return render(request, self.template_name, {"airline_name": "AeroLux Airlines"})


@login_required
def logout_view(request: HttpRequest):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("index")
