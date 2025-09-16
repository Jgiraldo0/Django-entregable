from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Question, Attempt


# Personalización del modelo de usuario
class UserAdmin(BaseUserAdmin):
    # Campos adicionales al editar un usuario (sin repetir email)
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Rol y datos adicionales", {"fields": ("role", "cedula")}),
    )

    # Campos al crear un usuario nuevo (aquí sí incluimos email)
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("username", "email", "first_name", "last_name", "cedula", "role", "password1", "password2"),
        }),
    )

    # Listado en el admin
    list_display = ("username", "email", "first_name", "last_name", "role", "cedula", "is_staff")
    list_filter = ("role", "is_staff", "is_superuser")
    search_fields = ("username", "email", "cedula")
    ordering = ("username",)


# Configuración de preguntas
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("text", "correct")
    search_fields = ("text",)


# Intentos de examen
class AttemptAdmin(admin.ModelAdmin):
    list_display = ("user", "score", "created_at")
    search_fields = ("user__username",)


# Registrar en el admin
admin.site.register(User, UserAdmin)
admin.site.register(Question, QuestionAdmin)
admin.site.register(Attempt, AttemptAdmin)
