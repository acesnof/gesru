from modulos.gestao.filters import *
from modulos.permissoes import admin_comando_2cmdt
from datetime import datetime, timedelta, date
from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.db.models import Value, CharField
from django.db.models.functions import Concat
from django.utils.timezone import now


@login_required(login_url="/login/")
@user_passes_test(admin_comando_2cmdt, login_url='/acesso_negado/')
def comando_2cmdt_dashboard(request):

    context = {}

    return render(request, 'gestao/comando/2cmdt/index.html', context)
