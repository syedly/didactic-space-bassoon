from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.contrib.auth.models import User

from .models import (
    QuizSession,
    Question,
    Option,
    UserAnswer,
    UserScore,
)

def index(request):
    return render(request, 'index.html')

def _get_user_score(user):
    """
    Helper function to safely get user score.
    Used only inside views.
    """
    if user.is_authenticated:
        score_obj = UserScore.objects.filter(user=user).first()
        return score_obj.total_score if score_obj else 0
    return 0


def quiz_view(request):
    """
    Display the latest active quiz the user has not yet solved.
    Stores score temporarily in session until user logs in.
    """
    user_score = _get_user_score(request.user)

    # Get the most recent active quiz session
    session = QuizSession.objects.filter(is_active=True).order_by("-start_time").first()

    if not session:
        return render(request, "message.html", {
            "message": "No quiz available right now. Please wait.",
            "user_score": user_score,
        })

    # Prevent re-submission for logged-in users
    if (
        request.user.is_authenticated
        and UserAnswer.objects.filter(session=session, user=request.user).exists()
    ):
        return render(request, "message.html", {
            "message": "You have already submitted this quiz. Please wait for the next one.",
            "user_score": user_score,
        })

    questions = session.questions.prefetch_related("options").all()

    if request.method == "POST":
        score = 0
        answers = []

        for q in questions:
            option_id = request.POST.get(f"q{q.id}")
            if option_id:
                opt = q.options.get(id=option_id)
                is_correct = opt.is_correct

                answers.append({
                    "question_id": q.id,
                    "option_id": opt.id,
                    "is_correct": is_correct,
                })

                if is_correct:
                    score += 1

        # Store pending quiz data in session
        request.session["pending_quiz_score"] = score
        request.session["pending_quiz_answers"] = answers
        request.session["pending_quiz_session_id"] = session.id

        # Redirect to login to save score
        return redirect("login")

    return render(request, "quiz.html", {
        "questions": questions,
        "user_score": user_score,
    })


def custom_login(request):
    """
    Custom login view that applies pending quiz score after login.
    """
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            # Apply pending quiz score if exists
            if request.session.get("pending_quiz_score") is not None:
                score = request.session.pop("pending_quiz_score")
                answers = request.session.pop("pending_quiz_answers", [])
                session_id = request.session.pop("pending_quiz_session_id")

                for ans in answers:
                    question = Question.objects.get(id=ans["question_id"])
                    option = Option.objects.get(id=ans["option_id"])

                    UserAnswer.objects.create(
                        session_id=session_id,
                        question=question,
                        selected_option=option,
                        is_correct=ans["is_correct"],
                        user=user,
                    )

                user_score_obj, _ = UserScore.objects.get_or_create(user=user)
                user_score_obj.total_score += score
                user_score_obj.save()

            return redirect("quiz")

        return render(request, "login.html", {
            "error": "Invalid credentials"
        })

    return render(request, "login.html")


@login_required
def result_view(request):
    """
    Display the cumulative score for the logged-in user.
    """
    user_score_obj, _ = UserScore.objects.get_or_create(user=request.user)

    return render(request, "result.html", {
        "total_score": user_score_obj.total_score,
        "user_score": user_score_obj.total_score,
    })


@login_required
def custom_logout(request):
    """
    Log out the currently logged-in user.
    """
    logout(request)
    return redirect("index")

def custom_signup(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if not username or not password:
            return render(request, "signup.html", {
                "error": "All fields are required."
            })

        if password != confirm_password:
            return render(request, "signup.html", {
                "error": "Passwords do not match."
            })

        try:
            user = User.objects.create_user(
                username=username,
                password=password
            )
        except IntegrityError:
            return render(request, "signup.html", {
                "error": "Username already exists."
            })

        # Log the user in
        login(request, user)

        # Apply pending quiz score (if quiz was taken before signup)
        if request.session.get("pending_quiz_score"):
            score = request.session.pop("pending_quiz_score")
            answers = request.session.pop("pending_quiz_answers")
            session_id = request.session.pop("pending_quiz_session_id")

            for ans in answers:
                question = Question.objects.get(id=ans["question_id"])
                option = Option.objects.get(id=ans["option_id"])

                UserAnswer.objects.create(
                    session_id=session_id,
                    question=question,
                    selected_option=option,
                    is_correct=ans["is_correct"],
                    user=user
                )

            user_score, created = UserScore.objects.get_or_create(user=user)
            user_score.total_score += score
            user_score.save()

        return redirect("quiz")

    return render(request, "signup.html")

def surveys(request):
    return render(request, 'surveys.html')

def rewards(request):
    return render(request, 'rewards.html')