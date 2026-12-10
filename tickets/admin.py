from django.contrib import admin
from .models import Ticket, TicketUpdate

# Register your models here.
admin.site.register(Ticket)
admin.site.register(TicketUpdate)
