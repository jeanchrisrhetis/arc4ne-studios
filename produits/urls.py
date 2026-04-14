from django.urls import path
from . import views
from django.urls import path
from .views import momo_request_to_pay
from .views import momo_check_status

urlpatterns = [
    # Accueil
    path('', views.accueil, name='accueil'),
    
    # Panier
    path('panier/', views.panier, name='panier'),
    
    # Voir produits
    path('produit/<int:pk>/', views.voir_produit, name='voir_produit'),

    # Ajouter au panier
    path('ajouter/<int:produit_id>/', views.ajouter_au_panier, name='ajouter_au_panier'),
    
    # Supprimer du panier
    path('panier/supprimer/<str:key>/', views.supprimer_du_panier, name='supprimer_du_panier'),
    
    path('clear-panier/', views.clear_panier, name='clear_panier'),

    path('momo-request-pay/', momo_request_to_pay, name='momo_request_pay'),

    path('momo/status/<str:external_id>/', momo_check_status, name='momo_status'),

]