from django.contrib import admin

from .models import Appointment, Doctor


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('name', 'specialization', 'user', 'get_appointment_count')
    search_fields = ('name', 'specialization', 'user__username', 'user__email')
    list_filter = ('specialization',)
    autocomplete_fields = ['user']
    
    def get_appointment_count(self, obj):
        return obj.appointments.count()
    get_appointment_count.short_description = 'Appointments'


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        'full_name',
        'doctor',
        'appointment_date',
        'appointment_time',
        'status',
        'patient',
    )
    search_fields = ('full_name', 'doctor__name', 'email', 'patient__username')
    list_filter = ('doctor', 'appointment_date', 'status')
    readonly_fields = ('created_at',)
