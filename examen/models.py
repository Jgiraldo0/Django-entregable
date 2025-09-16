from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail


class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Administrador'),
        ('candidate', 'Candidato'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, null=True, blank=True)
    cedula = models.CharField(max_length=30, unique=True, null=True, blank=True)
    email = models.EmailField(unique=True, null=False, blank=False)  

    def is_admin_role(self):
        return self.role == 'admin' or self.is_superuser

    def is_candidate_role(self):
        return self.role == 'candidate'


class Question(models.Model):
    text = models.TextField()
    option_a = models.CharField(max_length=255)
    option_b = models.CharField(max_length=255)
    option_c = models.CharField(max_length=255)
    CORRECT_CHOICES = [('A', 'A'), ('B', 'B'), ('C', 'C')]
    correct = models.CharField(max_length=1, choices=CORRECT_CHOICES)

    def __str__(self):
        return self.text[:60]


class Attempt(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    score = models.IntegerField()
    answers = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.score}"



@receiver(post_save, sender=User)
def send_candidate_credentials(sender, instance, created, **kwargs):
    if created and instance.is_candidate_role():
        subject = "Registro exitoso en el sistema de exámenes"
        message = (
            f"Hola {instance.username},\n\n"
            f"Has sido registrado exitosamente como candidato.\n\n"
            f"Tu usuario es: {instance.username}\n"
            f"Tu contraseña es la que te asignó el administrador.\n\n"
            f"Puedes iniciar sesión en el sistema usando tus credenciales.\n\n"
            f"Saludos,\nEl equipo de exámenes"
        )
        send_mail(
            subject,
            message,
            "noreply@tusistema.com", 
            [instance.email],
            fail_silently=False,
        )
