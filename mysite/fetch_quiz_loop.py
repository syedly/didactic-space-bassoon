import os
import django
import time
import requests
from html import unescape
from datetime import timedelta
from django.utils import timezone

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mysite.settings")
django.setup()

from myapp.models import QuizSession, Question, Option

QUIZ_API = "https://opentdb.com/api.php?amount=10&type=multiple"


def create_new_session():
    # deactivate old sessions
    QuizSession.objects.filter(is_active=True).update(is_active=False)

    session = QuizSession.objects.create(is_active=True)

    response = requests.get(QUIZ_API, timeout=10).json()

    for item in response["results"]:
        question = Question.objects.create(
            session=session,
            category=item["category"],
            difficulty=item["difficulty"],
            q_type=item["type"],
            text=unescape(item["question"]),
        )

        Option.objects.create(
            question=question,
            text=unescape(item["correct_answer"]),
            is_correct=True
        )

        for wrong in item["incorrect_answers"]:
            Option.objects.create(
                question=question,
                text=unescape(wrong),
                is_correct=False
            )

    print("New quiz session created")


if __name__ == "__main__":
    print("Quiz session scheduler started")

    while True:
        latest = QuizSession.objects.order_by("-start_time").first()

        if not latest or timezone.now() - latest.start_time >= timedelta(hours=12):
            create_new_session()

        time.sleep(300)  # check every 5 minutes
