from django.urls import path
from . import views

urlpatterns = [
    path('', views.add_route, name='add_route'),
    path('search/', views.search_node, name='search_node'),
    path('longest/', views.longest_path_view, name='longest_path'),
    path('shortest/', views.shortest_path_view, name='shortest_path'),
]