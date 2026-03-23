from django.db.models.signals import post_save
from django.dispatch import receiver
from accounts.models import CustomUser
from core.models import EmployeeProfile
from django.contrib.auth.signals import user_logged_in
from core.models import ActivityLog


@receiver(post_save, sender=CustomUser)
def create_employee_profile(sender, instance, created, **kwargs):
    if created:
        EmployeeProfile.objects.get_or_create(user=instance)


@receiver(post_save, sender=CustomUser)
def save_employee_profile(sender, instance, **kwargs):
    if hasattr(instance, "employeeprofile"):
        instance.employeeprofile.save()

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0]
    return request.META.get('REMOTE_ADDR')


@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    ActivityLog.objects.create(
        user=user,
        action="Logged in",
        ip_address=get_client_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT')
    )

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0]

    return request.META.get('REMOTE_ADDR', '0.0.0.0')

@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    ActivityLog.objects.create(
        user=user,
        action="Logged in",
        ip_address=get_client_ip(request),   # 👈 HERE
        user_agent=request.META.get('HTTP_USER_AGENT')
    )