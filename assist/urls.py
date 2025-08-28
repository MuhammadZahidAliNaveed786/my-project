from django.urls import path
from . import views

urlpatterns = [
    # Pages
    path('', views.home, name='home'),  # homepage
    path('forms/driving-licence/renew/', views.form_driving_licence, name='dl_form'),
    path('info/transport-policy/', views.info_transport_policy, name='info_transport_policy'),

    # APIs
    path('api/summarize', views.api_summarize, name='api_summarize'),
    path('api/form-assist', views.api_form_assist, name='api_form_assist'),
    path('api/navigate', views.api_navigate, name='api_navigate'),
]
