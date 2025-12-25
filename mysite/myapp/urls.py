from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.index, name='index'),
    path('quiz/', views.quiz_view, name='quiz'),
    path('login/', views.custom_login, name='login'),
    path('quiz/result/', views.result_view, name='quiz_result'),
    path('logout/', views.custom_logout, name='logout'),
    path("signup/", views.custom_signup, name="signup"),
    path("surveys/", views.surveys, name="surveys"),
    path("rewards/", views.rewards, name="rewards"),
]
