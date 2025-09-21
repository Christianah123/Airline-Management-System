from django.contrib import admin
from django.urls import path, include
from airline.views.general_views import index, dashboard, signup, CustomLoginView, logout_view

urlpatterns = [
    path('', index, name='index'),
    path('dashboard/', dashboard, name='dashboard'),
    path('signup/', signup, name='signup'),
    path('accounts/login/', CustomLoginView.as_view(), name='login'),
    path('accounts/logout/', logout_view, name='logout'),
    # Airline modules
    path('passengers/', include('airline.views.passenger.passenger_url')),
    path('bookings/', include('airline.views.booking.booking_url')),
    path('flights/', include('airline.views.flight.flight_url')),
    path('tickets/', include('airline.views.ticket.ticket_url')),
]
