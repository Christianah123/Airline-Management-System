
from django.contrib import admin
from airline.models import Booking, Cancellation, Flight, Passenger, Ticket

# Register your models here.
admin.site.site_header = "Airline Management System"
admin.site.site_title = "Airline Admin Portal"
admin.site.index_title = "Welcome to the Airline Management System"
admin.site.register(Passenger)
admin.site.register(Flight)
admin.site.register(Booking)
admin.site.register(Ticket)
admin.site.register(Cancellation)