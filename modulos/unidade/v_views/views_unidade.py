from django.shortcuts import render
from django.contrib.auth.decorators import login_required


@login_required(login_url="/login/")
def unidade(request):
    return render(request, 'unidade/index.html')
