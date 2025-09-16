import random
import string
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import User

def generar_password(longitud=8):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=longitud))

@receiver(post_save, sender=User)
def enviar_correo_candidato(sender, instance, created, **kwargs):
    if created and instance.role == "candidate" and instance.email:
        # Generar password aleatoria
        password = generar_password()
        instance.set_password(password)
        instance.save()

        subject = "Bienvenido al examen en línea"
        message = (
            f"Hola {instance.username},\n\n"
            "Has sido registrado como candidato.\n"
            f"Usuario: {instance.username}\n"
            f"Contraseña: {password}\n\n"
            "Puedes ingresar con estas credenciales para presentar el examen.\n\n"
            "¡Éxitos!"
        )
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [instance.email],
            fail_silently=False,
        )
