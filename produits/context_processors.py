# produits/context_processors.py

def cart_count(request):
    """
    Description:

    Parameters
    ----------
    :param request: INSERT DESCRIPTION
    :type request: type

    .
    """
    total_items = 0
    cart = request.session.get('panier', {})
    
    for value in cart.values():
        if isinstance(value, dict):
            total_items += value.get('quantity', 0)
        else:
            # Si la valeur est directement un entier (comme chez toi actuellement)
            total_items += int(value) if str(value).isdigit() else 0
    
    return {'panier_total_items': total_items}