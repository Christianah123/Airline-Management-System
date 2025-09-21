from django.urls import path

from airline.views.ticket import ticket_views


urlpatterns = [
    path('tickets/', ticket_views.ticket_list, name='ticket_list'),                       
    path('tickets/create/<str:booking_reference>/', ticket_views.ticket_create, name='ticket_create'),
    path("tickets/my/", ticket_views.my_tickets, name="mytickets"),             
    path('tickets/<str:ticket_number>/', ticket_views.ticket_detail, name='ticket_detail'),
    path('tickets/<str:ticket_number>/update/', ticket_views.ticket_update, name='ticket_update'), 
    path('tickets/<uuid:ticket_id>/delete/', ticket_views.ticket_delete, name='ticket_delete'), 
    path('tickets/delete-by-number/<str:ticket_number>/', ticket_views.ticket_delete_by_number, name='ticket_delete_by_number'),
]
    