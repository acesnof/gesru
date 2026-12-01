from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.permissoes import admin_em_seclog
from django.db.models import Q
from modulos.qop.models import QOPCargoPostoPessoal
from django.db.models import Max
from django.contrib.auth.models import User
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Count
from datetime import date, timedelta
from datetime import datetime
from modulos.gestao.models import *
from django.db.models import Sum, F, DecimalField, Case, When, Value
from calendar import monthrange
from collections import defaultdict


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog, login_url='/acesso_negado/')
def em_seclog_logistica_dashboard(request):
    context = {}

    return render(request, 'gestao/em/seclog/logistica/index.html', context)
