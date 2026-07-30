from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required(login_url="/login/")
def unidade_passar(request):
    context = {}
    return render(request, 'unidade/passar/index.html', context)
