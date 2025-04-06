
from django.urls import path
from .views import registration, login_view, home
from django.contrib.auth import views as auth_views
from .views import custom_password_reset_request 
from django.urls import reverse_lazy
from .views import profile_view
from django.conf import settings
from django.conf.urls.static import static
from .views import add_hero_memory, hero_detail_view, articles_list, add_article, article_detail, news_list, add_news, news_detail

urlpatterns = [
    path("logout/", auth_views.LogoutView.as_view(next_page="home"), name="logout"),
    path("registration/", registration, name="registration"),
    path("into/", login_view, name="login"),


    path("password_reset/", custom_password_reset_request, name="password_reset"),
    path("into", login_view, name="password_reset_done"),
    
    path('into/', auth_views.LoginView.as_view(), name='login'),
    path('password_reset_confirm/<uidb64>/<token>/', 
         auth_views.PasswordResetConfirmView.as_view(
             template_name='password_reset_confirm.html',
             success_url=reverse_lazy('password_reset_complete')
         ), 
         name='password_reset_confirm'),
    path('password_reset_complete/',
         auth_views.PasswordResetCompleteView.as_view(
             template_name='password_reset_complete.html'
         ),
         name='password_reset_complete'),
        path('my_cabinet/', profile_view, name='profile'),
    path('add-memory/', add_hero_memory, name='add_hero_memory'),
    path('hero/<int:pk>/', hero_detail_view, name='hero_detail'),
    # path('hero/delete/<int:hero_id>/', delete_hero, name='delete_hero'),
    path('articles/', articles_list, name='articles_list'),
    path('articles/add/', add_article, name='add_article'),
    path('articles/<slug:slug>/', article_detail, name='article_detail'),
    path('news/', news_list, name='news_list'),
    path('news/add/', add_news, name='add_news'),
    path('news/<int:pk>/', news_detail, name='news_detail'),

] 
