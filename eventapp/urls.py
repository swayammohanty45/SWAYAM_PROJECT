from django.urls import path
from . import views
urlpatterns = [
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('my-bookings/', views.my_bookings, name='my_bookings') ,
    path('event_list/', views.event_list, name='event_list'),
    path('<int:event_id>/', views.event_detail, name='event_detail'),
    path('create/', views.event_create, name='event_create'),
    path('update/<int:event_id>/', views.event_update, name='event_update'),
    path('delete/<int:event_id>/', views.event_delete, name='event_delete'),
    path('pay/<int:booking_id>/', views.make_payment, name='make_payment'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-bookings/', views.all_bookings, name='all_bookings'), 
    path("events/", views.event_list, name="event_list"),
    path("events/<int:event_id>/", views.event_detail, name="event_detail"),
    path("events/create/", views.create_event, name="create_event"),
    path("events/edit/<int:event_id>/", views.edit_event, name="edit_event"),
    path("events/delete/<int:event_id>/", views.delete_event, name="delete_event"),   
    path("my-bookings/", views.booking_history, name="booking_history"),
    path("all-bookings/", views.all_bookings, name="all_bookings"),
    path("bookings/cancel/<int:booking_id>/", views.cancel_booking, name="cancel_booking"),
    ]
