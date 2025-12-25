from django.contrib import admin
from myapp.models import *
# Register your models here.
admin.site.register(Question)
admin.site.register(Option)
admin.site.register(UserScore)