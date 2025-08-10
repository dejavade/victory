from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from .models import CustomUser
import re
from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserChangeForm
from .models import HeroMemory, Article, News
from .models import Lesson
from django.utils.text import slugify
import time

class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ['title', 'description', 'video_file', 'slug'] 
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'slug': forms.HiddenInput() 
        }
        labels = {
            'video_file': 'Видеофайл (макс. 50MB)',
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)


    def clean(self):
        cleaned_data = super().clean()
        title = cleaned_data.get('title')
        if title and not cleaned_data.get('slug'):

            cleaned_data['slug'] = f"{slugify(title)}-{int(time.time())}"[:200]
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.author = self.user
        if commit:
            instance.save()
        return instance
class HeroMemoryForm(forms.ModelForm):
    class Meta:
        model = HeroMemory
        fields = ['photo', 'full_name', 'rank', 'description', 'slug']  # Добавили slug
        widgets = {
            'photo': forms.FileInput(attrs={
                'class': 'form-control',
                'required': True,
                'accept': 'image/*'
            }),
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'required': True
            }),
            'rank': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Например: Лейтенант, Санитарка'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'required': True,
                'placeholder': 'Расскажите о боевом пути и подвигах'
            }),
            'slug': forms.HiddenInput()  # Добавляем скрытое поле для slug
        }

    def clean(self):
        cleaned_data = super().clean()
        full_name = cleaned_data.get('full_name')
        
        # Автоматически генерируем slug, если он не указан
        if full_name and not cleaned_data.get('slug'):
            cleaned_data['slug'] = f"{slugify(full_name)}-{int(time.time())}"[:200]
            
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        if not instance.slug:
            instance.slug = f"{slugify(instance.full_name)}-{int(time.time())}"[:200]
        if commit:
            instance.save()
        return instance
class CustomUserChangeForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'avatar']
    
    def __init__(self, *args, **kwargs):

        if 'instance' not in kwargs or not isinstance(kwargs['instance'], CustomUser):
            raise ValueError("Форма требует существующего пользователя")
        super().__init__(*args, **kwargs)


class NewsForm(forms.ModelForm):
    class Meta:
        model = News
        fields = ['title', 'content', 'image', 'slug']  # Добавили slug
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите заголовок новости'
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Введите содержание новости'
            }),
            'slug': forms.HiddenInput()  # Добавляем скрытое поле для slug
        }
        labels = {
            'title': 'Заголовок новости',
            'content': 'Содержание',
            'image': 'Изображение'
        }
        help_texts = {
            'image': 'Загрузите изображение для новости (необязательно)'
        }

    def clean(self):
        cleaned_data = super().clean()
        title = cleaned_data.get('title')
        
        # Автоматически генерируем slug, если он не указан
        if title and not cleaned_data.get('slug'):
            cleaned_data['slug'] = f"{slugify(title)}-{int(time.time())}"[:200]
            
        return cleaned_data
    


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ['title', 'content', 'image', 'slug']  # Добавили slug
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'slug': forms.HiddenInput()  # Скрытое поле для slug
        }
        labels = {
            'title': 'Заголовок статьи',
            'content': 'Текст статьи',
            'image': 'Изображение (необязательно)'
        }

    def clean(self):
        cleaned_data = super().clean()
        title = cleaned_data.get('title')
        
        # Автоматически генерируем slug, если он не указан
        if title and not cleaned_data.get('slug'):
            cleaned_data['slug'] = f"{slugify(title)}-{int(time.time())}"[:200]
            
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        if not instance.slug:
            instance.slug = f"{slugify(instance.title)}-{int(time.time())}"[:200]
        if commit:
            instance.save()
        return instance

class AvatarUploadForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['avatar']
        widgets = {
            'avatar': forms.FileInput(attrs={
                'accept': 'image/*',  
                'class': 'form-control'
            })
        }

class EmailAuthenticationForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)

class RegistrationForm(forms.ModelForm):
    password2 = forms.CharField(label='Подтверждение пароля', widget=forms.PasswordInput)

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'password']

    error_messages = {
        'first_name': {
            'required': 'Пожалуйста, введите ваше имя.',
            'max_length': 'Имя не может быть длиннее 50 символов.',
        },
        'last_name': {
            'required': 'Пожалуйста, введите вашу фамилию.',
            'max_length': 'Фамилия не может быть длиннее 50 символов.',
        },
        'email': {
            'required': 'Пожалуйста, введите ваш email.',
            'invalid': 'Введите корректный email.',
            'unique': 'Этот email уже зарегистрирован.',
        },
        'password': {
            'required': 'Пожалуйста, введите пароль.',
            'min_length': 'Пароль должен быть длиной хотя бы 8 символов.',
            'max_length': 'Пароль не может быть длиннее 128 символов.',
            'too_common': 'Пароль слишком простой.',
            'invalid': 'Пароль не должен содержать пробелов.',
        },
    }

    def clean_password2(self):
        password = self.cleaned_data.get('password')
        password2 = self.cleaned_data.get('password2')

        if password and password2:
            if password != password2:
                raise forms.ValidationError('Пароли не совпадают')
        return password2

    def clean_email(self):
        email = self.cleaned_data.get('email')

        try:
            validate_email(email)
        except ValidationError:
            raise forms.ValidationError('Введите корректный email.')


        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, email):
            raise forms.ValidationError('Введите корректный email.')


        return email
    
User = get_user_model()

class CustomPasswordResetForm(PasswordResetForm):
    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "Введите ваш email"}),
    )

    def clean_email(self):
        email = self.cleaned_data["email"]
        if not User.objects.filter(email=email).exists():
            raise forms.ValidationError("Пользователь с таким email не найден.")
        return email
    




import json




class WW2TestForm(forms.Form):
    answers = forms.CharField(widget=forms.HiddenInput())

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.correct_answers = {
            '1': '1939 году',
            '2': 'Оба ответа верны',
            '3': '22 июня',
            '4': 'Молотов',
            '5': 'Закрыл собой амбразуру',
            '6': 'В Ялте',
            '7': '1995',
            '8': 'План «Барбаросса»',
            '9': 'Москвы',
            '10': '5 декабря 1941 г.',
            '11': '872 дня',
            '12': 'Курская битва',
            '13': 'В 1967',
            '14': 'Василевский',
            '15': 'Багратион',
            '16': 'Берлинская наступательная операция',
            '17': '3',
            '18': 'Паулюс',
            '19': 'Будённый',
            '20': '13',
            '21': 'Эльба',
            '22': '250',
            '23': 'Александр Покрышкин',
            '24': 'Нюренберг',
            '25': '8 мая',
            '26': '1965',
            '27': 'Курская битва',
            '28': 'Давид Тухманов и Владимир Харитонов',
            '29': 'Битва за Киев',
            '30': 'Британские, американские, канадские'
        }


    def clean_answers(self):
        answers = self.cleaned_data.get('answers')
        try:
            answers_dict = json.loads(answers)
            if not isinstance(answers_dict, dict) or len(answers_dict) != 30:
                raise forms.ValidationError("Необходимо ответить на все вопросы")
            return answers_dict
        except json.JSONDecodeError:
            raise forms.ValidationError("Неверный формат ответов")

    def calculate_score(self):
        answers = self.cleaned_data.get('answers')
        score = 0
        results = {}
        
        for i in range(1, 31):
            question_key = str(i)
            user_answer = answers.get(question_key, '')
            correct_answer = self.correct_answers.get(question_key)
            
            results[question_key] = {
                'user_answer': user_answer,
                'correct_answer': correct_answer,
                'is_correct': user_answer == correct_answer
            }
            
            if user_answer == correct_answer:
                score += 1
        
        return score, results