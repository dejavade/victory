import logging
import time
from urllib.parse import urljoin
from django.db import IntegrityError
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm, SetPasswordForm
from django.contrib.auth.views import PasswordResetView
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes
from django.template.loader import render_to_string
from django.core.mail import send_mail, EmailMultiAlternatives
from django.conf import settings
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import ValidationError, PermissionDenied
from django.utils.html import strip_tags
from PIL import Image
import requests
from weasyprint import HTML
from io import BytesIO
from .models import HeroMemory, Article, News
from .forms import (RegistrationForm, EmailAuthenticationForm, CustomPasswordResetForm,
                   CustomUserChangeForm, AvatarUploadForm, HeroMemoryForm, ArticleForm, NewsForm)
from django.http import JsonResponse
from django.core import serializers
from .forms import (
    RegistrationForm, 
    EmailAuthenticationForm, 
    CustomPasswordResetForm,
    CustomUserChangeForm, 
    AvatarUploadForm, 
    HeroMemoryForm, 
    ArticleForm,
    NewsForm  # Добавьте этот импорт
)
from .forms import LessonForm
from .models import Lesson
from django.http import JsonResponse
from django.template.loader import get_template
from weasyprint import HTML
from io import BytesIO
from django.core.files.base import ContentFile

import os
from django.conf import settings
from datetime import datetime




from django.shortcuts import render, redirect
from django.http import JsonResponse
from .models import WW2TestResult
from .forms import WW2TestForm
from django.contrib.auth.decorators import login_required
import json

@login_required
def ww2_test(request):
    if request.method == 'POST':
        # Собираем данные формы вручную
        answers = {}
        for i in range(1, 31):
            question_key = f'question-{i}'
            answers[str(i)] = request.POST.get(question_key, '')
        
        # Создаем данные для формы
        form_data = {'answers': json.dumps(answers)}
        form = WW2TestForm(form_data)
        
        if form.is_valid():
            try:
                score, results = form.calculate_score()
                
                # Создаем и сохраняем результат теста
                test_result = WW2TestResult.objects.create(
                    user=request.user,
                    score=score,
                    max_score=30
                )
                
                # Генерируем сертификат
                certificate_file = test_result.generate_certificate(request)
                if certificate_file:
                    test_result.certificate.save(
                        f'certificate_{request.user.id}_{test_result.id}.pdf',
                        certificate_file
                    )
                    test_result.save()
                
                return render(request, 'ww2_results.html', {
                    'score': score,
                    'max_score': 30,
                    'medal': test_result.get_medal(),
                    'certificate_url': test_result.certificate.url if test_result.certificate else '#',
                    'results': results,
                    'percentage': round((score / 30) * 100)
                })
                
            except Exception as e:
                print(f"Error saving test result: {e}")
                return render(request, 'ww2_test_start.html', {
                    'has_previous_results': WW2TestResult.objects.filter(user=request.user).exists(),
                    'error': 'Произошла ошибка при сохранении результатов'
                })
        else:
            print(f"Form errors: {form.errors}")
            return render(request, 'ww2_test_start.html', {
                'has_previous_results': WW2TestResult.objects.filter(user=request.user).exists(),
                'error': 'Пожалуйста, ответьте на все вопросы'
            })
    
    has_previous_results = WW2TestResult.objects.filter(user=request.user).exists()
    return render(request, 'ww2_test_start.html', {
        'has_previous_results': has_previous_results
    })

@login_required
def ww2_test_questions(request):
    questions = [
        {'number': 1, 'question': "Вторая мировая война началась в ...", 'options': ["1941 году", "1939 году", "1938 году"]},
        {'number': 2, 'question': "Какие посты занимал Георгий Жуков во время Великой Отечественной войны?", 'options': ["Начальника Генерального штаба РККА", "Командующего Ленинградским фронтом", "Оба ответа верны"]},
        {'number': 3, 'question': "Какого числа произошло вторжение Германии в СССР?", 'options': ["22 июня", "25 июня", "20 июня"]},
        {'number': 4, 'question': "Кто выступил по радио с официальным обращением к гражданам СССР, сообщив о нападении Германии на СССР?", 'options': ["Сталин", "Молотов", "Жуков"]},
        {'number': 5, 'question': "Какой подвиг совершил Александр Матросов?", 'options': ["Закрыл собой амбразуру", "Взорвал танк", "Убил 30 фашистов за один бой"]},
        {'number': 6, 'question': "Где в феврале 1945 года прошла встреча Сталина, Рузвельта и Черчилля?", 'options': ["В Ленинграде", "В Смоленске", "В Ялте"]},
        {'number': 7, 'question': "В каком году впервые с распада СССР прошел парад в день 9 мая?", 'options': ["1995", "1994", "1996"]},
        {'number': 8, 'question': "Как назывался план вторжения в СССР?", 'options': ["План захвата СССР", "План «Амбразура»", "План «Барбаросса»"]},
        {'number': 9, 'question': "Защитой какого города прославились панфиловцы?", 'options': ["Москвы", "Сталинграда", "Ленинграда"]},
        {'number': 10, 'question': "Когда началось контрнаступление под Москвой?", 'options': ["10 декабря 1941 г.", "5 декабря 1941 г.", "7 декабря 1941 г."]},
        {'number': 11, 'question': "Сколько продолжалась блокада Ленинграда?", 'options': ["875 дней", "870 дней", "872 дня"]},
        {'number': 12, 'question': "Назовите самое крупное танковое сражение в истории, имевшее место во время Великой Отечественной войны?", 'options': ["Курская битва", "Битва за Сталинград", "Битва за Смоленск"]},
        {'number': 13, 'question': "В каком году был зажжен Вечный огонь на Могиле Неизвестного Солдата в Москве?", 'options': ["В 1968", "В 1967", "В 1966"]},
        {'number': 14, 'question': "Кто возглавлял Генеральный штаб СССР с 1942 по 1945 год?", 'options': ["Сталин", "Жуков", "Василевский"]},
        {'number': 15, 'question': "Как называлась операция по освобождению Белоруссии?", 'options': ["Освобождение Белоруссии", "Лотос", "Багратион"]},
        {'number': 16, 'question': "Как называлась операция, в ходе которой Красная Армия завершила Великую Отечественную войну?", 'options': ["Немецкая военная операция", "Московская наступательная операция", "Берлинская наступательная операция"]},
        {'number': 17, 'question': "Сколько парадов прошло на Красной площади Москвы за время Великой Отечественной войны?", 'options': ["3", "5", "4"]},
        {'number': 18, 'question': "Какой немецкий военачальник капитулировал в Сталинграде?", 'options': ["Паулюс", "Гитлер", "Гесс"]},
        {'number': 19, 'question': "Кто принимал парад на Красной Площади 7 ноября 1941 года?", 'options': ["Жуков", "Будённый", "Молотов"]},
        {'number': 20, 'question': "Скольким городам присвоено звание «Город-герой»?", 'options': ["12", "13", "14"]},
        {'number': 21, 'question': "На какой реке в 1945 году встретились американские и советские солдаты?", 'options': ["Эльба", "Волга", "Енисей"]},
        {'number': 22, 'question': "Сколько дней продолжалась оборона Севастополя?", 'options': ["260", "250", "255"]},
        {'number': 23, 'question': "Кто стал первым Трижды Героем Советского Союза?", 'options': ["Александр Покрышкин", "Георгий Захаров", "Леонид Золотаревский"]},
        {'number': 24, 'question': "В каком городе прошел международный суд над бывшими руководителями гитлеровской Германии?", 'options': ["Нюренберг", "Берлин", "Мюнхен"]},
        {'number': 25, 'question': "Какого числа Великобритания и Франция отмечают День Победы?", 'options': ["8 мая", "2 июля", "6 января"]},
        {'number': 26, 'question': "В каком году 9 мая стал выходным днем в СССР?", 'options': ["1945", "1965", "1954"]},
        {'number': 27, 'question': "Как называлась битва, в ходе которой произошло крупнейшее танковое сражение?", 'options': ["Курская битва", "Сталинградская битва", "Битва за Москву"]},
        {'number': 28, 'question': "Кто написал музыку и слова песни «День Победы»?", 'options': ["Давид Тухманов и Владимир Харитонов", "Александра Пахмутова и Николай Добронравов", "Вано Мурадели и Михаил Матусовский"]},
        {'number': 29, 'question': "Какая битва НЕ относится к 1941 году?", 'options': ["Битва за Киев", "Битва за Москву", "Смоленское сражение"]},
        {'number': 30, 'question': "Войска каких стран высадились в Нормандии 6 июня 1944 года?", 'options': ["Британские, американские, канадские", "Американские, французские, британские", "Канадские, американские, французские"]}
    ]
    return render(request, 'ww2_test_questions.html', {'questions': questions})


















@login_required
@user_passes_test(lambda u: u.is_superuser)
def add_lesson(request):
    if request.method == 'POST':
        form = LessonForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            try:
                lesson = form.save()
                messages.success(request, "Урок успешно добавлен!")
                return redirect('lessons_list')
            except IntegrityError:
                form.add_error(None, "Урок с таким названием уже существует")
    else:
        form = LessonForm(user=request.user)
    
    return render(request, 'add_lesson.html', {'form': form})

def lessons_list(request):
    lessons = Lesson.objects.all().order_by('-created_at')
    return render(request, 'lessons_list.html', {'lessons': lessons})
def stalingrad_battle(request):
    context = {
        'page_title': 'Сталинградская битва - коренной перелом в Великой Отечественной войне',
        'meta_description': 'Полная история Сталинградской битвы 1942-1943: хроника событий, герои, операция "Уран", значение победы и память о подвиге.',
    }
    return render(request, 'stalingrad_battle.html', context)

def kursk_battle(request):
    context = {
        'page_title': 'Курская битва - величайшее танковое сражение в истории',
        'meta_description': 'Полная история Курской битвы 1943 года: операция "Цитадель", Прохоровское сражение, хроника событий и историческое значение.',
    }
    return render(request, 'kursk_battle.html', context)
def actions(request):

    return render(request, 'actions.html')
def moscow_battle(request):
    context = {
        'page_title': 'Битва за Москву - решающее сражение Великой Отечественной',
        'meta_description': 'Подробная история битвы за Москву 1941-1942 годов: хроника событий, герои, значение победы и память о подвиге.',
    }
    return render(request, 'moscow_battle.html', context)

def add_hero_memory(request):
    if request.method == 'POST':
        memory = HeroMemory(
            user=request.user,
            photo=request.FILES['photo'],
            full_name=request.POST['full_name'],
            rank=request.POST.get('rank'),
            description=request.POST['description']
        )
        memory.save()
        return redirect('profile')
    return redirect('profile')
def east_prussia_operation(request):
    context = {
        'page_title': 'Восточно-Прусская операция - штурм цитадели германского милитаризма',
        'meta_description': 'Полная история Восточно-Прусской операции 1945 года: штурм Кёнигсберга, хроника событий и историческое значение.',
    }
    return render(request, 'east_prussia_operation.html', context)
@csrf_exempt
def hero_memories_api(request):
    memories = HeroMemory.objects.all()
    result = []
    for memory in memories:
        memory_data = {
            'id': memory.id,
            'full_name': memory.full_name,
            'rank': memory.rank,
            'description': memory.description,
            'created_at': memory.created_at,
            'photo': request.build_absolute_uri(memory.photo.url) if memory.photo else None
        }
        result.append(memory_data)
    return JsonResponse(result, safe=False)

def clean_avatar(self):
    avatar = self.cleaned_data.get('avatar')
    if avatar:
        if avatar.size > 2*1024*1024:
            raise ValidationError("Файл слишком большой (макс. 2MB)")
    return avatar

def save(self, *args, **kwargs):
    super().save(*args, **kwargs)
    if self.avatar:
        img = Image.open(self.avatar.path)
        if img.height > 300 or img.width > 300:
            output_size = (300, 300)
            img.thumbnail(output_size)
            img.save(self.avatar.path)

User = get_user_model()
logger = logging.getLogger(__name__)

def hero_detail_view(request, pk):
    hero = get_object_or_404(HeroMemory, pk=pk, user=request.user)
    return render(request, 'hero_detail.html', {'hero': hero})

@login_required(login_url='login')
def add_article(request):
    if request.method == 'POST':
        form = ArticleForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            article.save()
            messages.success(request, 'Статья успешно опубликована!')
            return redirect('articles_list')
    else:
        form = ArticleForm()
    return render(request, 'add_article.html', {'form': form})

def articles_list(request):
    articles = Article.objects.all().order_by('-created_at')
    return render(request, 'articles_list.html', {'articles': articles})

def article_detail(request, slug):
    article = get_object_or_404(Article, slug=slug)
    return render(request, 'article_detail.html', {'article': article})

@login_required(login_url='login')
def add_news(request):
    if not request.user.is_superuser:
        raise PermissionDenied
    
    if request.method == 'POST':
        form = NewsForm(request.POST, request.FILES)
        if form.is_valid():
            news = form.save()
            
            # Отправка email всем пользователям
            users = User.objects.filter(is_active=True)
            subject = f"Новая новость: {news.title}"
            
            for user in users:
                html_content = render_to_string('email/news_email.html', {
                    'news': news,
                    'user': user,
                    'site_url': settings.SITE_URL
                })
                
                msg = EmailMultiAlternatives(
                    subject,
                    strip_tags(html_content),
                    settings.DEFAULT_FROM_EMAIL,
                    [user.email]
                )
                msg.attach_alternative(html_content, "text/html")
                msg.send()
            
            messages.success(request, 'Новость успешно добавлена и отправлена пользователям!')
            return redirect('news_list')
    else:
        form = NewsForm()
    
    return render(request, 'add_news.html', {'form': form})

def news_list(request):
    news = News.objects.filter(is_published=True).order_by('-created_at')
    return render(request, 'news_list.html', {'news': news})

def news_detail(request, pk):
    news_item = get_object_or_404(News, pk=pk, is_published=True)
    return render(request, 'news_detail.html', {'news': news_item})

@login_required(login_url='login')
def profile_view(request):
    try:
        user = request.user
        
        if request.method == 'POST' and 'form_type' in request.POST:
            if request.POST['form_type'] == 'update_profile':
                form = CustomUserChangeForm(request.POST, request.FILES, instance=user)
                if form.is_valid():
                    form.save()
                    return redirect('profile')
            elif request.POST['form_type'] == 'add_hero':
                hero_form = HeroMemoryForm(request.POST, request.FILES)
                if hero_form.is_valid():
                    hero = hero_form.save(commit=False)
                    hero.user = user
                    hero.save()
                    return redirect('profile')
        else:
            form = CustomUserChangeForm(instance=user)
            hero_form = HeroMemoryForm()
        
        user_heroes = HeroMemory.objects.filter(user=user).order_by('-created_at')
        
        return render(request, 'profile.html', {
            'form': form,
            'hero_form': hero_form,
            'user_heroes': user_heroes,
            'last_added_hero': user_heroes.first() if user_heroes.exists() else None,
            'is_superuser': user.is_superuser
        })
    
    except Exception as e:
        messages.error(request, f"Произошла ошибка: {str(e)}")
        return redirect('login')


def custom_password_reset_request(request):
    if request.method == "POST":
        form = CustomPasswordResetForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                messages.error(request, "Пользователь с таким email не найден.")
                return redirect("password_reset")

            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            reset_url = urljoin(settings.SITE_URL, f"users/password_reset_confirm/{uid}/{token}/")

            subject = "Восстановление пароля"
            message = render_to_string("password_reset_email.html", {
                "reset_url": reset_url,
                "user": user
            })

            try:
                send_mail(
                    subject,
                    "",
                    settings.DEFAULT_FROM_EMAIL,
                    [email],
                    html_message=message,
                    fail_silently=False
                )
                messages.success(request, "Письмо с инструкцией отправлено на вашу почту.")
                return redirect("password_reset_done")
            except Exception as e:
                logger.error(f"Ошибка при отправке письма: {str(e)}", exc_info=True)
                messages.error(request, "Произошла ошибка при отправке письма.")
                return redirect("password_reset")
    else:
        form = CustomPasswordResetForm()

    return render(request, "password_reset_form.html", {"form": form})

def send_password_reset_email(user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    reset_url = urljoin(settings.SITE_URL, f"/password_reset_confirm/{uid}/{token}/")
    
    subject = "Сброс пароля"
    message = f"Для сброса пароля перейдите по ссылке: {reset_url}"
    try:
        user.email_user(subject, message)
        logger.info(f"Письмо для сброса пароля успешно отправлено пользователю с email: {user.email}")
    except Exception as e:
        logger.error(f"Ошибка при отправке письма для сброса пароля: {str(e)}")

def registration(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        logger.info(f"Данные регистрации: {request.POST}")
        
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Вы успешно зарегистрированы!")
            logger.info(f"Пользователь {user.email} успешно зарегистрирован и вошел в систему.")
            return redirect('home')
        else:
            messages.error(request, "Пожалуйста, исправьте ошибки в форме.")
            logger.warning("Ошибка при регистрации: форма не прошла валидацию.")
    else:
        form = RegistrationForm()
    
    return render(request, 'registration.html', {'form': form})

def home(request):
    return render(request, 'index.html')

def moscow_hero(request):
    return render(request, 'moscow_city.html')
def stalingrad_hero(request):
    return render(request, 'stalingrad_hero.html')
def sevastopol_city_hero(request):
    context = {
        'page_title': 'Севастополь - город-герой',
        'meta_description': 'Подвиг Севастополя в Великой Отечественной войне. Оборона 1941-1942, освобождение 1944 и память о героях.',
    }
    return render(request, 'sevastopol_city_hero.html', context)
def leningrad_hero(request):
    context = {
        'page_title': 'Ленинград - город-герой',
        'meta_description': 'Подвиг Ленинграда в Великой Отечественной войне. Блокада города, Дорога жизни и память о героях.',
    }
    return render(request, 'leningrad_hero.html', context)
def novorossiysk_hero(request):
    context = {
        'page_title': 'Новороссийск - город-герой',
        'meta_description': 'Подвиг Новороссийска в Великой Отечественной войне. Оборона Малой земли, освобождение города и память о героях.',
    }
    return render(request, 'novorossiysk_hero.html', context)

def kerch_hero(request):
    context = {
        'page_title': 'Керчь - город-герой',
        'meta_description': 'Подвиг Керчи в Великой Отечественной войне',
    }
    return render(request, 'kerch_hero.html', context)
def dnepr_battle(request):
    context = {
        'page_title': 'Битва за Днепр - крупнейшее сражение Великой Отечественной войны',
        'meta_description': 'Полная история битвы за Днепр 1943 года: форсирование, освобождение Киева, хроника событий и историческое значение.',
    }
    return render(request, 'dnepr_battle.html', context)
def smolensk_hero(request):
    context = {
        'page_title': 'Смоленск - город-герой',
        'meta_description': 'Подвиг Смоленска в Великой Отечественной войне. Смоленское сражение 1941 года, партизанское движение и память о героях.',
    }
    return render(request, 'smolensk_hero.html', context)
def baltic_operation(request):
    context = {
        'page_title': 'Прибалтийская операция - освобождение Советской Прибалтики',
        'meta_description': 'Полная история Прибалтийской операции 1944 года: освобождение Эстонии, Латвии и Литвы, хроника событий и историческое значение.',
    }
    return render(request, 'baltic_operation.html', context)
def brest_hero(request):
    context = {
        'page_title': 'Брест - город-герой',
        'meta_description': 'Подвиг Брестской крепости в Великой Отечественной войне. Оборона 1941 года и память о героях.',
    }
    return render(request, 'brest_hero.html', context)


def minsk_hero(request):
    context = {
        'page_title': 'Минск - город-герой',
        'meta_description': 'Подвиг Минска в Великой Отечественной войне',
    }
    return render(request, 'minsk_hero.html', context)

def tula_hero(request):
    context = {
        'page_title': 'Тула - город-герой',
        'meta_description': 'Подвиг Тулы в Великой Отечественной войне. Героическая оборона 1941 года и вклад оружейников в Победу.',
    }
    return render(request, 'tula_hero.html', context)


def login_view(request):
    if request.method == "POST":
        form = EmailAuthenticationForm(request.POST)
        logger.info(f"Данные авторизации: {request.POST}")

        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = authenticate(request=request, username=email, password=password)

            if user is not None and user.is_active:
                login(request, user)
                messages.success(request, "Вы успешно вошли!")
                logger.info(f"Пользователь {email} успешно авторизован.")
                return redirect("home")
            else:
                messages.error(request, "Неверный email или пароль.")
                logger.warning(f"Неудачная попытка входа для пользователя {email}.")
        else:
            messages.error(request, "Пожалуйста, исправьте ошибки в форме.")
            logger.warning("Ошибка при авторизации: форма не прошла валидацию.")
    else:
        form = EmailAuthenticationForm()

    return render(request, "into.html", {"form": form})

def password_reset(request):
    form = PasswordResetForm(request.POST or None)
    if form.is_valid():
        form.save(request=request)
        messages.success(request, "Инструкция по восстановлению пароля была отправлена на вашу почту.")
        logger.info(f"Инструкция по восстановлению пароля отправлена на email: {form.cleaned_data['email']}")
        return redirect('password_reset_done')
    return render(request, 'registration/password_reset_form.html', {'form': form})

def password_reset_confirm(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            form = SetPasswordForm(user, request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Пароль успешно изменен!")
                logger.info(f"Пароль для пользователя {user.email} успешно изменен.")
                return redirect('login')
        else:
            form = SetPasswordForm(user)
        return render(request, 'registration/password_reset_confirm.html', {'form': form})
    else:
        messages.error(request, "Ссылка для восстановления пароля устарела или неверна.")
        logger.warning(f"Неудачная попытка сброса пароля для пользователя {uidb64}. Неверная или устаревшая ссылка.")
        return redirect('password_reset')