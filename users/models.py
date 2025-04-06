from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
import os
from django.conf import settings
from django.urls import reverse
from django.utils.text import slugify
import time
import uuid
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db.utils import IntegrityError
from django.conf import settings
from django.db import models
from django.core.files.base import ContentFile
from io import BytesIO
from django.template.loader import get_template
from weasyprint import HTML
import os
from datetime import datetime



def validate_file_size(value):
    filesize = value.size
    if filesize > 50 * 1024 * 1024:  # 50MB
        raise ValidationError("Максимальный размер файла 50MB")

class BaseSlugModel(models.Model):
    """
    Абстрактная базовая модель с надежной генерацией slug
    """
    slug = models.SlugField(max_length=200, unique=True, blank=True)

    class Meta:
        abstract = True

    def generate_unique_slug(self, base_text):
        """
        Генерирует уникальный slug с проверкой в базе данных
        """
        base_slug = slugify(base_text)[:190]  
        unique_slug = base_slug
        counter = 1
        

        while self.__class__.objects.filter(slug=unique_slug).exists():
            unique_slug = f"{base_slug}-{int(time.time())}-{counter}"
            counter += 1
            if counter > 100: 
                unique_slug = f"{base_slug}-{uuid.uuid4().hex[:8]}"
                break
        
        return unique_slug

    def clean(self):
        """
        Валидация slug перед сохранением
        """
        if not self.slug:
            raise ValidationError({'slug': 'Slug не может быть пустым'})
        
        if self.__class__.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
            raise ValidationError({'slug': 'Этот slug уже используется'})

    def save(self, *args, **kwargs):
        """
        Автоматическая генерация slug при сохранении
        """
        if not self.slug:
            base_text = getattr(self, 'title', getattr(self, 'full_name', str(self)))
            self.slug = self.generate_unique_slug(base_text)
        
        try:
            self.full_clean() 
            super().save(*args, **kwargs)
        except IntegrityError as e:
            if 'slug' in str(e):  
                base_text = getattr(self, 'title', getattr(self, 'full_name', str(self)))
                self.slug = self.generate_unique_slug(f"{base_text}-{int(time.time())}")
                super().save(*args, **kwargs)
            else:
                raise

class Lesson(BaseSlugModel):
    title = models.CharField('Название', max_length=200)
    description = models.TextField('Описание')
    video_file = models.FileField(
        'Видеофайл', 
        upload_to='lessons/videos/', 
        validators=[
            FileExtensionValidator(allowed_extensions=['mp4', 'webm', 'ogg']),
            validate_file_size
        ]
    )
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE,
        related_name='lessons'
    )
    
    class Meta:
        verbose_name = 'Видеоурок'
        verbose_name_plural = 'Видеоуроки'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['author']),
        ]

    def __str__(self):
        return self.title
        
    def get_absolute_url(self):
        return reverse('lesson_detail', kwargs={'slug': self.slug})

def user_avatar_path(instance, filename):
    """Путь для сохранения аватара: media/users/<id>/avatars/<uuid>.<ext>"""
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4().hex}.{ext}"
    return os.path.join('users', str(instance.id), 'avatars', filename)

def hero_photo_path(instance, filename):
    """Путь для сохранения фото героя: media/hero_photos/user_<id>/<uuid>.<ext>"""
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4().hex}.{ext}"
    return os.path.join('hero_photos', f'user_{instance.user.id}', filename)

class CustomUserManager(BaseUserManager):
    """Менеджер для создания пользователей"""
    def create_user(self, email, first_name, last_name, password=None, **extra_fields):
        if not email:
            raise ValueError("У пользователя должен быть email")
        email = self.normalize_email(email)
        user = self.model(
            email=email, 
            first_name=first_name, 
            last_name=last_name,
            **extra_fields
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, first_name, last_name, password, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, first_name, last_name, password, **extra_fields)

class CustomUser(AbstractBaseUser, PermissionsMixin):
    """Кастомная модель пользователя"""
    email = models.EmailField(unique=True, verbose_name='Email')
    first_name = models.CharField(max_length=50, verbose_name='Имя')
    last_name = models.CharField(max_length=50, verbose_name='Фамилия')
    date_joined = models.DateTimeField(auto_now_add=True, verbose_name='Дата регистрации')
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    is_staff = models.BooleanField(default=False, verbose_name='Персонал')
    
    avatar = models.ImageField(
        upload_to=user_avatar_path,
        default='users/avatars/default.png',
        blank=True,
        verbose_name='Аватар',
        validators=[validate_file_size]
    )

    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    def __str__(self):
        return self.get_full_name()

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    def get_short_name(self):
        return self.first_name

    def delete(self, *args, **kwargs):
        """Удаление аватара при удалении пользователя"""
        if self.avatar and not self.avatar.name.endswith('default.png'):
            if os.path.exists(self.avatar.path):
                os.remove(self.avatar.path)
        super().delete(*args, **kwargs)

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['last_name', 'first_name']),
        ]

class HeroMemory(BaseSlugModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE,
        related_name='hero_memories',
        verbose_name='Пользователь'
    )
    photo = models.ImageField(
        upload_to=hero_photo_path,
        verbose_name='Фотография героя',
        validators=[validate_file_size]
    )
    full_name = models.CharField(
        max_length=100,
        verbose_name='Полное имя героя'
    )
    rank = models.CharField(
        max_length=50, 
        blank=True, 
        null=True,
        verbose_name='Звание/должность'
    )
    description = models.TextField(
        verbose_name='История подвига'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )

    class Meta:
        verbose_name = 'Память о герое'
        verbose_name_plural = 'Память о героях'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['user']),
            models.Index(fields=['full_name']),
        ]

    def __str__(self):
        return f"{self.full_name} ({self.user.get_full_name()})"

    def get_absolute_url(self):
        return reverse('hero_detail', kwargs={'slug': self.slug})

    def delete(self, *args, **kwargs):
        """Удаление фотографии героя при удалении записи"""
        if self.photo:
            if os.path.exists(self.photo.path):
                os.remove(self.photo.path)
        super().delete(*args, **kwargs)

class Article(BaseSlugModel):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='articles',
        verbose_name='Автор'
    )
    title = models.CharField(max_length=200, verbose_name='Заголовок')
    content = models.TextField(verbose_name='Содержание')
    image = models.ImageField(
        upload_to='articles/images/',
        blank=True,
        null=True,
        verbose_name='Изображение',
        validators=[validate_file_size]
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата публикации')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    is_published = models.BooleanField(default=True, verbose_name='Опубликовано')

    class Meta:
        verbose_name = 'Статья'
        verbose_name_plural = 'Статьи'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['author']),
            models.Index(fields=['slug']),
        ]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('article_detail', kwargs={'slug': self.slug})
    
    def delete(self, *args, **kwargs):
        """Удаление изображения при удалении статьи"""
        if self.image:
            if os.path.exists(self.image.path):
                os.remove(self.image.path)
        super().delete(*args, **kwargs)

class News(BaseSlugModel):
    title = models.CharField(max_length=200, verbose_name='Заголовок')
    content = models.TextField(verbose_name='Содержание')
    image = models.ImageField(
        upload_to='news/images/',
        blank=True,
        null=True,
        verbose_name='Изображение',
        validators=[validate_file_size]
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата публикации')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    is_published = models.BooleanField(default=True, verbose_name='Опубликовано')

    class Meta:
        verbose_name = 'Новость'
        verbose_name_plural = 'Новости'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['slug']),
        ]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('news_detail', kwargs={'slug': self.slug})
    
    def delete(self, *args, **kwargs):
        """Удаление изображения при удалении новости"""
        if self.image:
            if os.path.exists(self.image.path):
                os.remove(self.image.path)
        super().delete(*args, **kwargs)








class WW2TestResult(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE,
        related_name='ww2_test_results'
    )
    score = models.PositiveIntegerField('Баллы')
    max_score = models.PositiveIntegerField('Максимальный балл', default=30)
    date_taken = models.DateTimeField('Дата прохождения', auto_now_add=True)
    certificate = models.FileField(
        'Сертификат', 
        upload_to='certificates/ww2_test/',
        blank=True,
        null=True
    )

    class Meta:
        verbose_name = 'Результат теста по ВОВ'
        verbose_name_plural = 'Результаты тестов по ВОВ'
        ordering = ['-date_taken']

    def __str__(self):
        return f"Результат {self.user} - {self.score}/{self.max_score}"

    def get_medal(self):
        if self.score >= 27:
            return "gold"
        elif self.score >= 21:
            return "silver"
        elif self.score >= 15:
            return "bronze"
        else:
            return "none"

    def generate_certificate(self, request):
        if self.score >= 27:
            medal = "gold"
            achievement = "Отличное знание истории ВОВ"
        elif self.score >= 21:
            medal = "silver"
            achievement = "Хорошее знание истории ВОВ"
        elif self.score >= 15:
            medal = "bronze"
            achievement = "Базовое знание истории ВОВ"
        else:
            medal = "none"
            achievement = "Участие в тесте по истории ВОВ"
        
        context = {
            'user': self.user,
            'date': datetime.now().strftime("%d.%m.%Y"),
            'score': self.score,
            'max_score': self.max_score,
            'medal': medal,
            'achievement': achievement,
            'static_path': os.path.join(settings.BASE_DIR, 'static')
        }
        
        template = get_template('ww2_certificate.html')
        html_content = template.render(context)
        
        pdf_file = BytesIO()
        HTML(string=html_content, base_url=request.build_absolute_uri('/')).write_pdf(pdf_file)
        pdf_file.seek(0)
        
        return ContentFile(pdf_file.getvalue(), 'certificate.pdf')

