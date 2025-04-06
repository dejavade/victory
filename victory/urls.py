"""
URL configuration for victory project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from users.views import  home
from django.conf import settings
from django.conf.urls.static import static
from users.views import ww2_test, dnepr_battle,  ww2_test_questions, actions, east_prussia_operation, baltic_operation, stalingrad_battle,kursk_battle, moscow_battle, add_lesson, lessons_list, hero_memories_api, login_view, registration, moscow_hero, stalingrad_hero, sevastopol_city_hero, leningrad_hero, novorossiysk_hero, kerch_hero, smolensk_hero, minsk_hero, tula_hero, brest_hero

urlpatterns = [
    path('', home, name='home'), 
    path("users/", include("users.urls")),
    path('admin/', admin.site.urls),
     path('api/memories/', hero_memories_api, name='memories-api'),
     path("users/into/", login_view, name="login"),
     path("users/registration/", registration, name="registration"),
    path('Moscow_city_hero/', moscow_hero, name='moscow_hero'),
    path('Stalingrad_city_hero/', stalingrad_hero, name='stalingrad_hero'),
    path('Sevastopol_city_hero/', sevastopol_city_hero, name='Sevastopol_city_hero'),
    path('Leningrad_city_hero/', leningrad_hero, name='leningrad_hero'),
    path('Novorossyisk_city_hero/', novorossiysk_hero, name='novorossiysk_hero'),
    path('Kerch_city_hero/', kerch_hero, name='kerch_hero'),
    path('Smolensk_city_hero/', smolensk_hero, name='smolensk_hero'),
    path('Minsk_city_hero/', minsk_hero, name='minsk_hero'),
    path('Brest_city_hero/', brest_hero, name='brest_hero'),
    path('tula_city_hero/', tula_hero, name='tula_hero'),
    path('lessons/', lessons_list, name='lessons_list'),
    path('lessons/add/', add_lesson, name='add_lesson'),
    path('Moscow_battle/', moscow_battle, name='moscow_battle'),
    path('Stalingrad_battle/', stalingrad_battle, name='stalingrad_battle'),
    path('Kursk_battle/', kursk_battle, name='kursk_battle'),
    path('Dnepr_battle/', dnepr_battle, name='dnepr_battle'),
    path('Baltic_battle/', baltic_operation, name='baltic_operation'),
    path('EastPrussia_battle/', east_prussia_operation, name='east_prussia_operation'),
    path('activity/', actions, name='actions'),
    path('ww2-test/', ww2_test, name='ww2_test'),
    path('ww2-test/questions/', ww2_test_questions, name='ww2_test_questions'),
    # path('moscow-battle/', moscow, name='moscow'),
    # path('stalingrad-battle', stalin, name='stalin'),
    # path('kursk-battle', kursk, name='kursk'),
    # path('dnepr-battle', denpr, name='denpr'),
    # path('baltic-operation', baltic, name='baltic'),
    # path('east-prussia-operation', prus, name='prus'),
] 



if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

