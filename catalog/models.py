import uuid
from django.db import models


class Facility(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField('Название', max_length=200)
    address = models.CharField('Адрес', max_length=300, blank=True)
    description = models.TextField('Описание', blank=True)

    def __str__(self):
        return self.name


class Hall(models.Model):
    class Category(models.TextChoices):
        GYM = 'gym', 'Тренажёрка'
        FITNESS = 'fitness', 'Фитнес'
        YOGA = 'yoga', 'Йога'
        COURT = 'court', 'Игровой зал/корт'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    facility = models.ForeignKey(Facility, on_delete=models.CASCADE, related_name='halls')
    name = models.CharField('Название', max_length=200)
    category = models.CharField('Категория', max_length=20, choices=Category.choices)
    capacity = models.PositiveIntegerField('Вместимость', default=1)
    active = models.BooleanField('Активен', default=True)

    def __str__(self):
        return f'{self.name} ({self.facility.name})'
