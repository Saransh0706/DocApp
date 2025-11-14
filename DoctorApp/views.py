from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from .forms import AppointmentForm, UserRegistrationForm
from .models import Appointment, Doctor


def landing_page(request):
    upcoming_appointments = None
    if request.user.is_authenticated:
        upcoming_appointments = (
            request.user.appointments.select_related('doctor').all()[:5]
        )
    return render(
        request,
        'DoctorApp/landing.html',
        {'upcoming_appointments': upcoming_appointments},
    )


def signup_view(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome! Your account has been created.')
            return redirect('landing')
    else:
        form = UserRegistrationForm()
    return render(request, 'DoctorApp/signup.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, 'You are now logged in.')
            return redirect('landing')
        else:
            messages.error(request, 'Please check your username and password.')
    else:
        form = AuthenticationForm()
    return render(request, 'DoctorApp/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('landing')


@login_required
def book_appointment(request):
    doctor_queryset = Doctor.objects.order_by('name')
    if not doctor_queryset.exists():
        messages.info(
            request,
            'There are currently no doctors available. '
            'Please contact the admin to add doctors.',
        )
        return render(
            request,
            'DoctorApp/appointment.html',
            {'form': None, 'appointments': request.user.appointments.all()},
        )

    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.patient = request.user
            appointment.status = 'pending'
            appointment.save()
            messages.success(request, 'Appointment booked successfully!')
            return redirect('appointments')
    else:
        form = AppointmentForm(
            initial={
                'full_name': request.user.get_full_name() or request.user.username,
                'email': request.user.email,
            }
        )
    user_appointments = (
        request.user.appointments.select_related('doctor').all()
    )
    return render(
        request,
        'DoctorApp/appointment.html',
        {'form': form, 'appointments': user_appointments},
    )


def is_doctor(user):
    """Check if user is linked to a doctor profile."""
    return hasattr(user, 'doctor_profile') and user.doctor_profile is not None


def doctor_required(view_func):
    """Decorator to ensure only doctors can access a view."""
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not is_doctor(request.user):
            raise PermissionDenied("You must be a doctor to access this page.")
        return view_func(request, *args, **kwargs)
    return wrapper


@login_required
@doctor_required
def doctor_dashboard(request):
    """Doctor dashboard showing all appointments."""
    doctor = request.user.doctor_profile
    appointments = Appointment.objects.filter(
        doctor=doctor
    ).select_related('patient').order_by('-appointment_date', '-appointment_time')
    
    # Group by status
    pending_appointments = appointments.filter(status='pending')
    accepted_appointments = appointments.filter(status='accepted')
    rejected_appointments = appointments.filter(status='rejected')
    
    return render(
        request,
        'DoctorApp/doctor_dashboard.html',
        {
            'doctor': doctor,
            'pending_appointments': pending_appointments,
            'accepted_appointments': accepted_appointments,
            'rejected_appointments': rejected_appointments,
            'all_appointments': appointments,
        },
    )


@login_required
@doctor_required
def accept_appointment(request, appointment_id):
    """Accept an appointment."""
    appointment = get_object_or_404(
        Appointment,
        id=appointment_id,
        doctor=request.user.doctor_profile,
    )
    
    if appointment.status != 'pending':
        messages.warning(request, 'This appointment has already been processed.')
        return redirect('doctor_dashboard')
    
    appointment.status = 'accepted'
    appointment.save()
    messages.success(request, f'Appointment with {appointment.full_name} has been accepted.')
    return redirect('doctor_dashboard')


@login_required
@doctor_required
def reject_appointment(request, appointment_id):
    """Reject an appointment."""
    appointment = get_object_or_404(
        Appointment,
        id=appointment_id,
        doctor=request.user.doctor_profile,
    )
    
    if appointment.status != 'pending':
        messages.warning(request, 'This appointment has already been processed.')
        return redirect('doctor_dashboard')
    
    appointment.status = 'rejected'
    appointment.save()
    messages.info(request, f'Appointment with {appointment.full_name} has been rejected.')
    return redirect('doctor_dashboard')
