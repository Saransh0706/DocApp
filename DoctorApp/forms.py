from datetime import datetime, time, timedelta

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Appointment, Doctor


def build_timeslot_choices() -> list[tuple[str, str]]:
    slots: list[tuple[str, str]] = []
    current = datetime.combine(datetime.today(), time(8, 30))
    end = datetime.combine(datetime.today(), time(20, 30))
    interval = timedelta(minutes=30)

    while current <= end:
        current_time = current.time()
        if not time(13, 0) <= current_time < time(15, 0):
            value = current_time.strftime('%H:%M')
            label = current_time.strftime('%I:%M %p').lstrip('0')
            slots.append((value, label))
        current += interval
    return slots


TIME_SLOT_CHOICES = build_timeslot_choices()


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'password1', 'password2')


class AppointmentForm(forms.ModelForm):
    appointment_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    appointment_time = forms.TypedChoiceField(
        choices=TIME_SLOT_CHOICES,
        coerce=lambda value: datetime.strptime(value, '%H:%M').time(),
    )

    class Meta:
        model = Appointment
        fields = [
            'full_name',
            'email',
            'doctor',
            'appointment_date',
            'appointment_time',
            'symptoms',
        ]
        widgets = {
            'symptoms': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        doctor_queryset = Doctor.objects.order_by('name')
        self.fields['doctor'].queryset = doctor_queryset
        self.fields['doctor'].empty_label = 'Select a doctor'
        if not self.initial.get('appointment_time') and TIME_SLOT_CHOICES:
            self.initial['appointment_time'] = TIME_SLOT_CHOICES[0][0]
        if (
            not self.initial.get('doctor')
            and doctor_queryset.exists()
            and self.fields['doctor'].initial is None
        ):
            self.initial['doctor'] = doctor_queryset.first().pk

    def clean(self):
        cleaned_data = super().clean()
        doctor = cleaned_data.get('doctor')
        appointment_date = cleaned_data.get('appointment_date')
        appointment_time = cleaned_data.get('appointment_time')

        if doctor and appointment_date and appointment_time:
            conflict = Appointment.objects.filter(
                doctor=doctor,
                appointment_date=appointment_date,
                appointment_time=appointment_time,
            ).exclude(status='rejected')
            if self.instance.pk:
                conflict = conflict.exclude(pk=self.instance.pk)
            if conflict.exists():
                raise forms.ValidationError(
                    'This doctor already has an appointment scheduled at the '
                    'selected time. Please choose another slot.'
                )
        return cleaned_data

