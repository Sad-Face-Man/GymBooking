from django.contrib.auth.models import AbstractUser
from django.db import models
from .managers import UserManager  # <-- ДОБАВИЛИ


class User(AbstractUser):
    USER = 'user'
    ADMIN = 'admin'
    ROLE_CHOICES = [(USER, 'Пользователь'), (ADMIN, 'Администратор')]

    username = None
    email = models.EmailField('Email', unique=True)

    full_name = models.CharField('ФИО', max_length=255, blank=True)
    role = models.CharField('Роль', max_length=10, choices=ROLE_CHOICES, default=USER)
    created_at = models.DateTimeField('Создан', auto_now_add=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = UserManager()  # <-- ДОБАВИЛИ

    def __str__(self):
        return self.email
