from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .models import Transaction


@login_required
def liste(request):
    """Seulement les transactions de l'utilisateur connecté."""
    transactions = Transaction.objects.filter(utilisateur=request.user)[:100]
    return render(request, "transactions/liste.html", {"transactions": transactions})


@login_required
def detail(request, pk):
    """La transaction d'un autre utilisateur donne une erreur 404."""
    transaction = get_object_or_404(Transaction, pk=pk, utilisateur=request.user)
    return render(request, "transactions/detail.html", {"t": transaction})
