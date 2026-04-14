from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from .models import Produit
from django.shortcuts import render
from django.shortcuts import render, get_object_or_404

import uuid
import requests
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import base64
from django.conf import settings


@csrf_exempt
def momo_request_to_pay(request):
    """
    Description:

    Parameters
    ----------
    :param request: INSERT DESCRIPTION
    :type request: type

    .
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            phone = data.get('phone')
            amount = "100"

            SUBSCRIPTION_KEY = settings.MOMO_SUBSCRIPTION_KEY
            API_USER = settings.MOMO_API_USER
            API_KEY = settings.MOMO_API_KEY
            BASE_URL = settings.MOMO_BASE_URL
            
            # 1. Obtenir le token
            auth_string = f"{API_USER}:{API_KEY}"
            basic_auth = base64.b64encode(auth_string.encode()).decode()

            token_headers = {
                'Ocp-Apim-Subscription-Key': SUBSCRIPTION_KEY,
                'Authorization': f'Basic {basic_auth}'
            }

            token_res = requests.post(
                f"{BASE_URL}/collection/token/",
                headers=token_headers
            )

            if token_res.status_code != 200:
                return JsonResponse({
                    'error': 'Erreur token',
                    'details': token_res.text
                }, status=400)

            access_token = token_res.json().get('access_token')

            # 2. Générer un UUID propre ✅
            external_id = str(uuid.uuid4())

            payload = {
                "amount": amount,
                "currency": "EUR",  # ← XOF en production
                "externalId": external_id,
                "payer": {
                    "partyIdType": "MSISDN",
                    "partyId": phone
                },
                "payerMessage": "Test 100 Fcfa - ARC4NE",
                "payeeNote": "Merci pour le test"
            }

            pay_headers = {
                'Authorization': f'Bearer {access_token}',
                'Ocp-Apim-Subscription-Key': SUBSCRIPTION_KEY,
                'X-Reference-Id': external_id,
                'X-Target-Environment': 'sandbox',
                'Content-Type': 'application/json'
            }

            pay_res = requests.post(
                f"{BASE_URL}/collection/v1_0/requesttopay",
                headers=pay_headers,
                json=payload
            )

            return JsonResponse({
                'status': pay_res.status_code,
                'message': 'Demande envoyée' if pay_res.status_code == 202 else 'Erreur',
                'externalId': external_id
            })

        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Méthode non autorisée'}, status=405)

def momo_check_status(request, external_id):
    """
    Description:

    Parameters
    ----------
    :param request: INSERT DESCRIPTION
    :type request: type
    :param external_id: INSERT DESCRIPTION
    :type external_id: type

    .
    """
    SUBSCRIPTION_KEY = settings.MOMO_SUBSCRIPTION_KEY
    API_USER = settings.MOMO_API_USER
    API_KEY = settings.MOMO_API_KEY
    BASE_URL = settings.MOMO_BASE_URL

    # Générer le token
    auth_string = f"{API_USER}:{API_KEY}"
    basic_auth = base64.b64encode(auth_string.encode()).decode()

    token_res = requests.post(
        f"{BASE_URL}/collection/token/",
        headers={
            'Ocp-Apim-Subscription-Key': SUBSCRIPTION_KEY,
            'Authorization': f'Basic {basic_auth}'
        }
    )

    access_token = token_res.json().get('access_token')

    # Vérifier le statut
    status_res = requests.get(
        f"{BASE_URL}/collection/v1_0/requesttopay/{external_id}",
        headers={
            'Authorization': f'Bearer {access_token}',
            'Ocp-Apim-Subscription-Key': SUBSCRIPTION_KEY,
            'X-Target-Environment': 'sandbox',
        }
    )

    return JsonResponse(status_res.json())

def accueil(request):
    """
    Description:

    Parameters
    ----------
    :param request: INSERT DESCRIPTION
    :type request: type

    .
    """
    produits = Produit.objects.all()
    
    # Calcul du nombre total d'articles dans le panier
    panier = request.session.get('panier', {})
    total_items = 0
    
    for item in panier.values():
        if isinstance(item, dict):
            total_items += int(item.get('quantite', 1))
    
    context = {
        'produits': produits,
        'total_items': total_items,      # ← Variable importante
    }
    
    return render(request, 'accueil.html', context)
    
def voir_produit(request, pk):
    """
    Description:

    Parameters
    ----------
    :param request: INSERT DESCRIPTION
    :type request: type
    :param pk: INSERT DESCRIPTION
    :type pk: type

    .
    """
    produit = get_object_or_404(Produit, pk=pk)
    
    # On récupère aussi d'autres produits pour la section "Produits similaires" (optionnel mais recommandé)
    produits_similaires = Produit.objects.exclude(pk=pk)[:4]
    
    context = {
        'produit': produit,
        'produits_similaires': produits_similaires,
    }
    
    return render(request, 'voir_produit.html', context)
    
def ajouter_au_panier(request, produit_id):
    """
    Description:

    Parameters
    ----------
    :param request: INSERT DESCRIPTION
    :type request: type
    :param produit_id: INSERT DESCRIPTION
    :type produit_id: type

    .
    """
    produit = get_object_or_404(Produit, id=produit_id)
    taille = request.POST.get('taille', 'L')          # Récupère la taille choisie
    
    # Clé unique = produit_id + taille
    key = f"{produit_id}_{taille}"

    # Récupération ou création du panier
    panier = request.session.get('panier', {})

    if key in panier:
        # Le produit existe déjà → on augmente seulement la quantité
        panier[key]['quantite'] += 1
        messages.info(request, f"Quantité de {produit.nom} ({taille}) augmentée.")
    else:
        # Nouveau produit dans le panier
        panier[key] = {
            'produit_id': produit.id,
            'nom': produit.nom,
            'prix': float(produit.prix),
            'taille': taille,
            'image': produit.image.url if produit.image else '',
            'quantite': 1
        }
        messages.success(request, f"{produit.nom} ({taille}) ajouté au panier !")

    request.session['panier'] = panier
    request.session.modified = True

    return redirect('panier')

def panier(request):
    """
    Description:

    Parameters
    ----------
    :param request: INSERT DESCRIPTION
    :type request: type

    .
    """
    panier_session = request.session.get('panier', {})
    articles = []
    total = 0

    for key, item in panier_session.items():
        try:
            produit_id = int(key.split('_')[0])
            produit = Produit.objects.get(id=produit_id)

            quantite = int(item.get('quantite', 1))
            prix_unitaire = float(item.get('prix', produit.prix))
            sous_total = prix_unitaire * quantite

            article = {
                'key': key,
                'produit': produit,
                'nom': item.get('nom', produit.nom),
                'prix_unitaire': prix_unitaire,
                'taille': item.get('taille', 'L'),
                'quantite': quantite,
                'image': item.get('image', ''),
                'sous_total': sous_total
            }
            articles.append(article)
            total += sous_total

        except (ValueError, Produit.DoesNotExist, TypeError):
            continue

    context = {
        'articles': articles,
        'total': round(total, 0),
    }
    
    return render(request, 'panier.html', context)

def supprimer_du_panier(request, key):
    """
    Description:

    Parameters
    ----------
    :param request: INSERT DESCRIPTION
    :type request: type
    :param key: INSERT DESCRIPTION
    :type key: type

    .
    """
    panier = request.session.get('panier', {})
    
    if key in panier:
        del panier[key]
        request.session['panier'] = panier
        request.session.modified = True
        # messages.success(request, "Article supprimé du panier.")
    
    return redirect('panier')

def clear_panier(request):
    """
    Description:

    Parameters
    ----------
    :param request: INSERT DESCRIPTION
    :type request: type

    .
    """
    if 'panier' in request.session:
        request.session['panier'] = {}
        request.session.modified = True
    return redirect('accueil')   # ou 'panier'    