from .cart import count


def cart_count(request):
    """Cart badge in the pharmacy nav (0 for anonymous / supplier users)."""
    user = getattr(request, "user", None)
    if user and user.is_authenticated and user.is_pharmacy:
        return {"cart_count": count(request)}
    return {"cart_count": 0}
