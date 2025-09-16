from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django import forms
from .models import Question, Attempt, User


# Formulario de login
class LoginForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={"class": "form-control"}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={"class": "form-control"}))


def login_view(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data["username"],
                password=form.cleaned_data["password"],
            )
            if user:
                login(request, user)

                # Si es admin -> va al panel de administración de Django
                if hasattr(user, "is_admin_role") and user.is_admin_role():
                    return redirect("/admin/")

                # Si es candidato -> lo mandamos al examen o al resultado
                if user.is_candidate_role():
                    if hasattr(user, "attempt"):  # ya presentó
                        return redirect("resultado")
                    return redirect("examen")
    else:
        form = LoginForm()
    return render(request, "login.html", {"form": form})


@login_required
def examen_view(request):
    user = request.user

    # Evitar que un admin pueda entrar al examen
    if hasattr(user, "is_admin_role") and user.is_admin_role():
        return redirect("/admin/")

    if hasattr(user, "attempt"):  # ya presentó
        return redirect("resultado")

    questions = Question.objects.all()[:10]

    if request.method == "POST":
        answers = {}
        score = 0
        for q in questions:
            ans = request.POST.get(f"q{q.id}")
            answers[str(q.id)] = ans
            if ans == q.correct:
                score += 1

        Attempt.objects.create(user=user, score=score, answers=answers)
        return redirect("resultado")

    return render(request, "examen.html", {"questions": questions})


@login_required
def resultado_view(request):
    # Solo candidatos pueden ver su resultado
    if hasattr(request.user, "is_admin_role") and request.user.is_admin_role():
        return redirect("/admin/")

    attempt = getattr(request.user, "attempt", None)
    return render(request, "resultado.html", {"attempt": attempt})


@login_required
def dashboard_view(request):
    # Solo admins pueden ver el dashboard
    if not (hasattr(request.user, "is_admin_role") and request.user.is_admin_role()):
        return redirect("examen")

    # listar candidatos con sus intentos
    candidatos = User.objects.filter(role="candidate").select_related("attempt")
    return render(request, "dashboard.html", {"candidatos": candidatos})
