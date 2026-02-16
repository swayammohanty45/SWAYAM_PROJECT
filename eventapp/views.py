from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm
from django.contrib import messages
from .forms import UserSignUpForm
from .models import Profile
from django.contrib.auth.decorators import login_required
from .models import Event
from .forms import EventForm
from eventapp.models import Event
from .forms import BookingForm
from .models import Booking, Payment
from functools import wraps
from django.contrib.auth.models import User
from django.db.models import Sum
# from .utils import send_booking_email
# from .utils import generate_booking_pdf, send_booking_email
from django.http import FileResponse
# from .utils import send_booking_email, generate_qr_code, generate_booking_pdf
# from django.http import FileResponse
# from django.views.decorators.cache import never_cache 
 
# from django.contrib.auth.decorators import login_required
#


def signup_view(request):
    if request.method == "POST":
        form = UserSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.profile.role = 'user'  # always normal user
            user.profile.save()
            messages.success(request, "Account created! Please login.")
            return redirect('login')
    else:
        form = UserSignUpForm()
    return render(request, 'eventapp/signup.html', {'form': form})


#LOGIN 
# def login_view(request):
#     # Check if already logged in (session already exists)
#     if request.user.is_authenticated:
#         if request.session.get('user_id'):
#             if request.user.profile.role == 'admin':
#                 return redirect('admin_dashboard')
#             else:
#                 return redirect('event_list')

#     if request.method == "POST":
#         form = AuthenticationForm(request, data=request.POST)
#         if form.is_valid():# inbuilt validation
#             username = form.cleaned_data.get("username")
#             password = form.cleaned_data.get("password")
#             user = authenticate(username=username, password=password)
#             if user:
#                 # Session is CREATED here
#                 login(request, user)  
#                 # Redirect based on role
#                 if user.profile.role == 'admin':
#                     return redirect('admin_dashboard')
#                 else:
#                     return redirect('event_list')
#     else:
#         form = AuthenticationForm()
#     return render(request, 'eventapp/login.html', {'form': form})


def login_view(request):
    # If already logged in
    if request.user.is_authenticated:
        if request.user.profile.role == 'admin':
            return redirect('admin_dashboard')
        else:
            return redirect('event_list')

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            user = authenticate(username=username, password=password)
            if user:
                login(request, user)  
                if user.profile.role == 'admin':
                    return redirect('admin_dashboard')
                else:
                    return redirect('event_list')
    else:
        form = AuthenticationForm()
    return render(request, 'eventapp/login.html', {'form': form})


# LOGOUT 
def logout_view(request):
    # Session is DESTROYED here
    logout(request)           
    request.session.flush()   # but i use this for extra protection
    return redirect('login')

# List all events
@login_required(login_url='login')
def event_list(request):
    events = Event.objects.all().order_by("date")
    # Get filter parameters from GET request
    search_date = request.GET.get('date')
    search_category = request.GET.get('category')
    search_venue = request.GET.get('venue')
    # Apply filters
    if search_date:
        events = events.filter(date=search_date)
    if search_category:
        events = events.filter(category__icontains=search_category)
    if search_venue:
        events = events.filter(venue__icontains=search_venue)
    d = {
        'events': events,
        'search_date': search_date or '',
        'search_category': search_category or '',
        'search_venue': search_venue or '',#here i use  or ''' because it stores empty string instread of none
    }
    return render(request, 'eventapp/event_list.html', d)
 
@login_required
def event_detail(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    # Handle booking only for normal users
    if request.method == "POST" and request.user.username.lower() not in ["admin1", "admin2"]:
        num_tickets = int(request.POST.get("num_tickets", 1))

        if num_tickets > event.available_seats:
            messages.error(request, "Not enough seats available!")
            return redirect("event_detail", event_id=event.id)

        # Create booking
        Booking.objects.create(
            user=request.user,
            event=event,
            num_stickets=num_tickets,
            status="confirmed"
        )

        # Reduce available seats
        event.available_seats -= num_tickets
        event.save()

        messages.success(request, f"Successfully booked {num_tickets} ticket(s) for {event.title}!")
        return redirect("booking_history")  # Redirect to user's bookings

    d = {
        "event": event
    }
    return render(request, "eventapp/event_detail.html", d)


@login_required
def booking_history(request):
    bookings = Booking.objects.filter(user=request.user).select_related("event").order_by("-id")
    return render(request, "eventapp/booking_history.html", {"bookings": bookings})



#ADMIN SIDE

# Admin check helper
def is_admin(user):
    return user.is_authenticated and hasattr(user, 'profile') and user.profile.role == 'admin'


@login_required
def event_create(request):
    if not is_admin(request.user):
        messages.error(request, "You are not allowed to add events.")
        return redirect('event_list')

    if request.method == "POST":
        form = EventForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Event created successfully!")
            return redirect('event_list')
    else:
        form = EventForm()
    return render(request, 'eventapp/add_event.html', {'form': form})


@login_required
def event_update(request, event_id):
    if not is_admin(request.user):
        messages.error(request, "You are not allowed to update events.")
        return redirect('event_list')

    event = get_object_or_404(Event, id=event_id)
    if request.method == "POST":
        form = EventForm(request.POST, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, "Event updated successfully!")
            return redirect('event_list')
    else:
        form = EventForm(instance=event)
    return render(request, 'eventapp/event_form.html', {'form': form})


@login_required
def event_delete(request, event_id):
    if not is_admin(request.user):
        messages.error(request, "You are not allowed to delete events.")
        return redirect('event_list')

    event = get_object_or_404(Event, id=event_id)
    event.delete()
    messages.success(request, "Event deleted successfully!")
    return redirect('event_list')

#for USER 
# Book ticket

@login_required
def book_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    if request.method == "POST":
        num_tickets = int(request.POST.get('num_tickets', 1))

        if num_tickets > event.available_seats:
            messages.error(request, "Not enough seats available.")
            return redirect('event_detail', event_id=event.id)

        # Create booking
        booking = Booking.objects.create(
            user=request.user,
            event=event,
            num_tickets=num_tickets,
            status='confirmed'
        )

        # Reduce available seats
        event.available_seats -= num_tickets
        event.save()

        # Generate QR code
        # generate_qr_code(booking)

        # Send confirmation email
        subject = f"Booking Confirmed: {event.title}"
        message = f"Hello {request.user.username},\n\nYour booking for {event.title} ({num_tickets} tickets) is confirmed."
        # send_booking_email(request.user.email, subject, message)

        messages.success(request, "Booking confirmed! QR code generated and email sent.")
        return redirect('my_bookings')

    return render(request, 'eventapp/event_detail.html', {'event': event})

@login_required
def download_booking_pdf(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    # buffer = generate_booking_pdf(booking)
    return FileResponse(as_attachment=True, filename=f'booking_{booking.id}.pdf')
# return FileResponse(buffer, as_attachment=True, filename=f'booking_{booking.id}.pdf')

# View user’s bookings
@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user)
    return render(request, 'eventapp/my_bookings.html', {'bookings': bookings})


# Cancel a booking
@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)

    if booking.status == 'confirmed':
        booking.status = 'cancelled'
        booking.save()
        # return seats
        booking.event.available_seats += booking.num_tickets
        booking.event.save()
        messages.success(request, "Booking cancelled and seats restored.")
    else:
        messages.warning(request, "This booking is already cancelled.")
    return redirect('my_bookings')

#ADMIN

@login_required
def all_bookings(request):
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'admin':
        messages.error(request, "Only admins can view all bookings.")
        return redirect('event_list')

    bookings = Booking.objects.all()
    return render(request, 'eventapp/all_bookings.html', {'bookings': bookings})

@login_required
def make_payment(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)

    # simulate amount from booking
    amount = booking.event.price * booking.num_tickets

    if request.method == "POST":
        # In real system, payment gateway logic goes here
        payment = Payment.objects.create(
            booking=booking,
            amount=amount,
            payment_status='paid',
            transaction_id='TXN123456'  # simulate transaction id
        )
        messages.success(request, "Payment successful!")
        return redirect('my_bookings')

    return render(request, 'eventapp/make_payment.html', {'booking': booking, 'amount': amount})


@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)

    if booking.status == 'cancelled':
        messages.info(request, "Booking already cancelled.")
    else:
        booking.status = 'cancelled'
        booking.save()

        # Return seats to event
        booking.event.available_seats += booking.num_tickets
        booking.event.save()

        # Send email
        subject = f"Booking Cancelled: {booking.event.title}"
        message = f"Hello {request.user.username},\n\nYour booking for {booking.event.title} has been cancelled."
        # send_booking_email(request.user.email, subject, message)

        messages.success(request, "Booking cancelled! Email sent.")

    return redirect('my_bookings')

# Check if user is admin
def admin_required(view_func):
    """
    Only allow users with username 'admin1' or 'admin2' to access the view.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.username.lower() in ["admin1", "admin2"]:
            return view_func(request, *args, **kwargs)
        else:
            messages.error(request, "Access denied. Admins only.")
            return redirect('event_list')
    return wrapper
 
@login_required
@admin_required
def all_bookings(request):
    bookings = Booking.objects.select_related("user", "event").all().order_by("-id")
    return render(request, "eventapp/all_bookings.html", {"bookings": bookings})

# Admin Dashboard
@login_required
@admin_required
def admin_dashboard(request):
    # Optional: prevent non-admin users from accessing
    if not request.user.profile.role == 'admin':
        return redirect('event_list')

    # Collect stats
    total_events = Event.objects.count()
    total_users = User.objects.count()
    total_bookings = Booking.objects.count()

    # Revenue: assumes Booking has a "price" field
    total_revenue = Booking.objects.aggregate(total=Sum('payment'))['total'] or 0

    context = {
        'total_events': total_events,
        'total_users': total_users,
        'total_bookings': total_bookings,
        'total_revenue': total_revenue,
    }
    return render(request, 'eventapp/admin_dashboard.html', context)

# def admin_dashboard(request):
#     events = Event.objects.all()
#     bookings = Booking.objects.all()
#     return render(request, 'eventapp/admin_dashboard.html', {'events': events, 'bookings': bookings})
# # Add Event
@login_required
@admin_required
def add_event(request):
    if request.method == "POST":
        title = request.POST['title']
        description = request.POST.get('description', '')
        date = request.POST['date']
        time = request.POST['time']
        venue = request.POST['venue']
        price = request.POST['price']
        seats = request.POST['available_seats']
        category = request.POST.get('category', '')

        Event.objects.create(
            title=title,
            description=description,
            date=date,
            time=time,
            venue=venue,
            price=price,
            available_seats=seats,
            category=category
        )
        messages.success(request, "Event added successfully.")
        return redirect('admin_dashboard')
    return render(request, 'eventapp/add_event.html')


# Edit Event

@login_required
@admin_required
def edit_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    if request.method == "POST":
        event.title = request.POST['title']
        event.description = request.POST.get('description', '')
        event.date = request.POST['date']
        event.time = request.POST['time']
        event.venue = request.POST['venue']
        event.price = request.POST['price']
        event.available_seats = request.POST['available_seats']
        event.category = request.POST.get('category', '')
        event.save()
        messages.success(request, "Event updated successfully.")
        return redirect('admin_dashboard')

    return render(request, 'eventapp/editevent.html', {'event': event})

 
# Delete Event
 
@login_required
@admin_required
def delete_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    event.delete()
    messages.success(request, "Event deleted successfully.")
    return redirect('admin_dashboard')



@login_required
@admin_required
def all_bookings(request):
    bookings = Booking.objects.select_related("user", "event").all()
    return render(request, "eventapp/all_bookings.html", {"bookings": bookings})

 
@login_required
def event_detail(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    # Only users with role = user can book
    if request.method == "POST" and hasattr(request.user, "profile") and request.user.profile.role == "user":
        try:
            num_tickets = int(request.POST.get("num_tickets", 0))
        except ValueError:
            messages.error(request, "Invalid ticket number.")
            return redirect("event_detail", event_id=event.id)

        if num_tickets < 1:
            messages.error(request, "You must book at least 1 ticket.")
        elif num_tickets > event.available_seats:
            messages.error(request, "Not enough seats available.")
        else:
            # Save booking
            Booking.objects.create(
                user=request.user,
                event=event,
                num_tickets=num_tickets,
                status="confirmed"
            )
            # Update seats
            event.available_seats -= num_tickets
            event.save()

            messages.success(request, f"Successfully booked {num_tickets} ticket(s) for {event.title}.")
            return redirect("my_bookings")  # send user to My Bookings page

    return render(request, "eventapp/event_detail.html", {"event": event})
# Delete Event

@login_required
@admin_required
def delete_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    event.delete()
    messages.success(request, "Event deleted successfully.")
    return redirect('event_list')


# Add Event (simple)
@login_required
@admin_required
def create_event(request):
    if request.method == "POST":
        Event.objects.create(
            title=request.POST['title'],
            description=request.POST.get('description', ''),
            date=request.POST['date'],
            time=request.POST['time'],
            venue=request.POST['venue'],
            price=request.POST['price'],
            available_seats=request.POST['available_seats'],
            category=request.POST.get('category', '')
        )
        messages.success(request, "Event created successfully.")
        return redirect('event_list')
    return render(request, 'eventapp/create_event.html')


@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)

    if booking.status == "confirmed":
        # Return seats to event
        booking.event.available_seats += booking.num_tickets
        booking.event.save()
        # Update status
        booking.status = "cancelled"
        booking.save()
        messages.success(request, "Your booking has been cancelled.")
    else:
        messages.warning(request, "This booking is already cancelled.")
    return redirect("my_bookings")


