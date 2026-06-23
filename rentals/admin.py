from django.contrib import admin
from .models import Rental, Reservation


@admin.register(Rental)
class RentalAdmin(admin.ModelAdmin):
    list_display  = ['user','book','start_date','end_date','status']
    list_filter   = ['status']
    search_fields = ['user__username','book__title']

    @admin.action(description='Marquer comme retourné')
    def mark_returned(self, request, queryset):
        for r in queryset:
            r.mark_returned()
    actions = ['mark_returned']


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ['user','book','reserved_for_date','status','created_at']
    list_filter  = ['status']
