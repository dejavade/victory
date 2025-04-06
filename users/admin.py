from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, HeroMemory
from .models import CustomUser, HeroMemory, Article, News, Lesson, WW2TestResult

# Кастомная админка для пользователя
class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'first_name', 'last_name', 'is_staff', 'is_active')
    list_filter = ('is_staff', 'is_active')
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'avatar')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'first_name', 'last_name', 'password1', 'password2'),
        }),
    )
    search_fields = ('email', 'first_name', 'last_name')
    ordering = ('email',)

# Админка для памяти о героях
class HeroMemoryAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'user', 'rank', 'created_at')
    list_filter = ('user', 'created_at')
    search_fields = ('full_name', 'rank', 'description')
    readonly_fields = ('slug', 'created_at')
    date_hierarchy = 'created_at'

# Админка для статей
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'created_at', 'is_published')
    list_filter = ('is_published', 'author', 'created_at')
    search_fields = ('title', 'content')
    readonly_fields = ('slug', 'created_at', 'updated_at')
    date_hierarchy = 'created_at'
    prepopulated_fields = {'slug': ('title',)}
    raw_id_fields = ('author',)

# Админка для новостей
class NewsAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at', 'is_published')
    list_filter = ('is_published', 'created_at')
    search_fields = ('title', 'content')
    readonly_fields = ('slug', 'created_at', 'updated_at')
    date_hierarchy = 'created_at'
    prepopulated_fields = {'slug': ('title',)}

# Админка для уроков
class LessonAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'created_at')
    list_filter = ('author', 'created_at')
    search_fields = ('title', 'description')
    readonly_fields = ('slug', 'created_at')
    date_hierarchy = 'created_at'
    raw_id_fields = ('author',)

# Регистрация моделей
admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(HeroMemory, HeroMemoryAdmin)
admin.site.register(Article, ArticleAdmin)
admin.site.register(News, NewsAdmin)
admin.site.register(Lesson, LessonAdmin)
admin.site.register(WW2TestResult)
