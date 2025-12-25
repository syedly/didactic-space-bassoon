from django.db import models
from django.contrib.auth.models import User

class QuizSession(models.Model):
    start_time = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

class Question(models.Model):
    session = models.ForeignKey(QuizSession, related_name="questions", on_delete=models.CASCADE)
    category = models.CharField(max_length=100)
    difficulty = models.CharField(max_length=20)
    q_type = models.CharField(max_length=20)
    text = models.TextField()

class Option(models.Model):
    question = models.ForeignKey(Question, related_name="options", on_delete=models.CASCADE)
    text = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)

class UserAnswer(models.Model):
    session = models.ForeignKey(QuizSession, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_option = models.ForeignKey(Option, on_delete=models.CASCADE)
    is_correct = models.BooleanField()
    # No user field here — we only save user later when they log in
    user = models.ForeignKey(User, on_delete=models.CASCADE) 

class UserScore(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    total_score = models.IntegerField(default=0)

    
