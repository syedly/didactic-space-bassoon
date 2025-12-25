# from django.shortcuts import render, redirect
# from django.contrib.auth import login, authenticate
# from django.contrib.auth.decorators import login_required
# from django.contrib.auth import logout
# from .models import QuizSession, Question, Option, UserAnswer, UserScore

# def quiz_view(request):
#     """
#     Display the latest active quiz the user has not yet solved.
#     Stores score temporarily in session until user logs in.
#     """
#     # Get the most recent active session
#     session = QuizSession.objects.filter(is_active=True).order_by('-start_time').first()

#     if not session:
#         return render(request, "message.html", {
#             "message": "No quiz available right now. Please wait."
#         })

#     # Check if the user has already submitted answers for this session
#     if request.user.is_authenticated and UserAnswer.objects.filter(session=session, user=request.user).exists():
#         return render(request, "message.html", {
#             "message": "You have already submitted this quiz. Please wait for the next one."
#         })

#     questions = session.questions.prefetch_related("options").all()

#     if request.method == "POST":
#         score = 0
#         answers = []

#         # Process each question
#         for q in questions:
#             option_id = request.POST.get(str(q.id))
#             if option_id:
#                 opt = q.options.get(id=option_id)
#                 correct = opt.is_correct

#                 answers.append({
#                     "question_id": q.id,
#                     "option_id": opt.id,
#                     "is_correct": correct
#                 })

#                 if correct:
#                     score += 1

#         # Save quiz score and answers temporarily in session
#         request.session["pending_quiz_score"] = score
#         request.session["pending_quiz_answers"] = answers
#         request.session["pending_quiz_session_id"] = session.id

#         # Redirect user to login/signup to save the score
#         return redirect("login")  # make sure 'login' URL exists in urls.py

#     return render(request, "quiz.html", {"questions": questions})


# def custom_login(request):
#     """
#     Custom login view that also applies pending quiz score after login.
#     """
#     if request.method == "POST":
#         username = request.POST.get("username")
#         password = request.POST.get("password")
#         user = authenticate(request, username=username, password=password)

#         if user is not None:
#             login(request, user)

#             # Apply pending quiz score if exists
#             if request.session.get("pending_quiz_score"):
#                 score = request.session.pop("pending_quiz_score")
#                 answers = request.session.pop("pending_quiz_answers")
#                 session_id = request.session.pop("pending_quiz_session_id")

#                 # Save all user answers
#                 for ans in answers:
#                     question = Question.objects.get(id=ans["question_id"])
#                     option = Option.objects.get(id=ans["option_id"])
#                     UserAnswer.objects.create(
#                         session_id=session_id,
#                         question=question,
#                         selected_option=option,
#                         is_correct=ans["is_correct"],
#                         user=user
#                     )

#                 # Update cumulative score
#                 user_score, created = UserScore.objects.get_or_create(user=user)
#                 user_score.total_score += score
#                 user_score.save()

#             # Redirect to result page
#             return redirect("quiz_result")  # make sure this URL exists

#         else:
#             return render(request, "login.html", {"error": "Invalid credentials"})

#     return render(request, "login.html")


# @login_required
# def result_view(request):
#     """
#     Display the cumulative score for the logged-in user.
#     """
#     user_score, created = UserScore.objects.get_or_create(user=request.user)
#     return render(request, "result.html", {"total_score": user_score.total_score})

# @login_required
# def custom_logout(request):
#     """
#     Log out the currently logged-in user.
#     """
#     logout(request)
#     return redirect('quiz') 
