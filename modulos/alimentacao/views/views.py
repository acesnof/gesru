from django.urls import reverse
from django.http import HttpResponseRedirect
from django.shortcuts import render
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from modulos.alimentacao.models import *


# Login
def alimentacao_login(request):
    context = {}
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            if request.GET.get('next', None):
                return HttpResponseRedirect(request.GET['next'])
            return HttpResponseRedirect(reverse('alimentacao_inicio'))
        else:
            context['erro'] = 'As credênciais de acesso estão incorretas!'
            return render(request, "alimentacao/login.html", context)
    else:
        return render(request, "alimentacao/login.html", context)


@login_required(login_url="/login/")
def alimentacao_inicio(request):
    context = {}
    context['user'] = request.user
    context['hoje'] = datetime.date.today()
    context['hora'] = datetime.datetime.now().strftime('%H:%M')
    context['data_hora'] = datetime.datetime.now()
    context['time'] = datetime.datetime.now().time()
    context['marcacoes'] = AlimentacaoMarcacoes.objects.all()

    return render(request, "alimentacao/inicio.html", context)


def alimentacao_logout(request):
    if request.method == "POST":
        logout(request)
        return HttpResponseRedirect(reverse('alimentacao_login'))
