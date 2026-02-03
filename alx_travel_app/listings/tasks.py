from celery import shared_task
from django.core.mail import send_mail

@shared_task
def send_payment_confirmation_email(email, tx_ref):
    """
    Task to send payment confirmation email asynchronously.
    """
    subject = 'Payment Confirmation'
    message = f'Thank you! Your payment with transaction reference {tx_ref} was successful.'
    from_email = 'noreply@alxtravel.com'
    recipient_list = [email]

    send_mail(
        subject,
        message,
        from_email,
        recipient_list,
        fail_silently=False,
    )
    return f"Email sent to {email} for Ref: {tx_ref}"