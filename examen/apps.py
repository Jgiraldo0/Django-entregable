from django.apps import AppConfig


class ExamenConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'examen'

    def ready(self):
        import examen.signals  # Asegura que las señales se registren
