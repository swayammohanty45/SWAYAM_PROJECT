# from django.core.mail import send_mail
# from django.conf import settings
# import qrcode
# from io import BytesIO
# from django.core.files import File
# from reportlab.pdfgen import canvas

# def send_booking_email(user_email, subject, message):
#     send_mail(
#         subject,
#         message,
#         settings.DEFAULT_FROM_EMAIL,
#         [user_email],
#         fail_silently=False,
#     )


# # -------------------------------
# # Send booking email
# # -------------------------------
# def send_booking_email(user_email, subject, message):
#     send_mail(
#         subject,
#         message,
#         settings.DEFAULT_FROM_EMAIL,
#         [user_email],
#         fail_silently=False,
#     )

# # -------------------------------
# # Generate QR code for booking
# # -------------------------------
# def generate_qr_code(booking):
#     qr_data = f"BookingID:{booking.id}, User:{booking.user.username}, Event:{booking.event.title}"
#     qr_img = qrcode.make(qr_data)
#     buffer = BytesIO()
#     qr_img.save(buffer, format='PNG')
#     filename = f"booking_{booking.id}_qr.png"
#     booking.qr.save(filename, File(buffer), save=True)

# # -------------------------------
# # Generate PDF for booking
# # -------------------------------
# def generate_booking_pdf(booking):
#     buffer = BytesIO()
#     p = canvas.Canvas(buffer)
#     p.drawString(100, 800, f"Booking Confirmation for {booking.event.title}")
#     p.drawString(100, 780, f"Name: {booking.user.username}")
#     p.drawString(100, 760, f"Tickets: {booking.num_tickets}")
#     p.drawString(100, 740, f"Date: {booking.event.date}")
#     p.drawString(100, 720, f"Venue: {booking.event.venue}")
#     p.showPage()
#     p.save()
#     buffer.seek(0)
#     return buffer
