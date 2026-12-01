from modulos.gestao.forms import FecharRegistoMeritoDispensaForm
from modulos.gestao.situacoes_diarias_acoes import render_situacao_acao
from modulos.gestao.verificacao_licencas import dados_verificacao_licenca, paginar_historico_licencas, render_adicionar_periodo

from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.permissoes import admin_em_secpes_pessoal
from django.db.models import Q, Count, F, Max
from django.db.models import Sum
from datetime import timedelta
from modulos.qop.models import QOPCargoPostoPessoal
from datetime import timedelta, date
from django.db.models import Sum
from django.db.models import Count
from django.db.models.functions import TruncMonth, TruncDay
import json
from django.http import JsonResponse
from django.db.models import Sum


# Secretaria - Situação Diária - Coletivo - Gestão - Mérito/Dispensa - Lista
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_merito_dispensa_lista(request):
    dias_merito_dispensa = PessoaVinculadaGestaoDiasMerito.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(fechado=False)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=dias_merito_dispensa)

    context = {
        'dias_merito_dispensa': dias_merito_dispensa,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/comum/situacoes_diarias/gestao/coletivo/dias_merito_dispensa/lista_em_secpes.html',
                  context)


# Secretaria - Situação Diária - Coletivo - Gestão - Mérito/Dispensa - Lista Global
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_merito_dispensa_lista_global(request):
    dias_merito_dispensa = PessoaVinculadaGestaoDiasMerito.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=dias_merito_dispensa)

    context = {
        **paginar_historico_licencas(request, pessoas_vinculadas_filter.qs),
        'dias_merito_dispensa': dias_merito_dispensa,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request,
                  'gestao/comum/situacoes_diarias/gestao/coletivo/dias_merito_dispensa/lista_global_em_secpes.html',
                  context)



# Secretaria - Situação Diária - Coletivo - Gestão - Mérito/Dispensa - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_merito_dispensa_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()

    merito_dispensa = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pk)

    form = PessoaVinculadaGestaoDiasMeritoForm(request.POST or None, request.FILES or None, instance=merito_dispensa)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dia(s) de mérito/dispensa editado(s) com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_pessoas_vinculadas_gestao_merito_dispensa_lista"))

    context = {
        "merito_dispensa": merito_dispensa,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render_situacao_acao(request, "editar.html", context, area="em_secpes",
                                 pasta="gestao/comum/situacoes_diarias/gestao/coletivo/dias_merito_dispensa/", titulo="Editar concess\u00e3o", voltar_url=reverse("em_secpes_pessoas_vinculadas_gestao_merito_dispensa_lista"))


# Secretaria - Situação Diária - Coletivo - Gestão - Mérito/Dispensa - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_merito_dispensa_apagar(request, pk=None):

    merito_dispensa = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pk)

    if request.method == 'POST':
        merito_dispensa.delete()
        messages.success(request, 'Dia(s) de mérito/dispensa apagado(s) com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_pessoas_vinculadas_gestao_merito_dispensa_lista"))
    else:
        context = {
            "merito_dispensa": merito_dispensa,
        }
    return render_situacao_acao(request, "apagar.html", context, area="em_secpes",
                                 pasta="gestao/comum/situacoes_diarias/gestao/coletivo/dias_merito_dispensa/", titulo="Apagar concess\u00e3o", voltar_url=reverse("em_secpes_pessoas_vinculadas_gestao_merito_dispensa_lista"))









# Secretaria - Situação Diária - Individual - Gestão - Mérito/Dispensa - Lista
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_merito_dispensa_individual(request, pk=None):
    user = get_object_or_404(User, id=pk)
    dias_merito_dispensa = PessoaVinculadaGestaoDiasMerito.objects.filter(Q(user_id=pk) & Q(fechado=False))

    situacao_diaria_dias_merito_dispensa = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user_id=pk) & (Q(artigo__codigo_artigo="LMER") | Q(artigo__codigo_artigo="DISP")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=dias_merito_dispensa)

    context = {
        'user': user,
        'dias_merito_dispensa': dias_merito_dispensa,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'situacao_diaria_dias_merito_dispensa': situacao_diaria_dias_merito_dispensa,
    }

    return render(request, 'gestao/comum/situacoes_diarias/gestao/individual/dias_merito_dispensa/lista.html',
                  context)

# Secretaria - Situação Diária - Individual - Gestão - Mérito/Dispensa - Lista Global
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_merito_dispensa_individual_global(request, pk=None):
    user = get_object_or_404(User, id=pk)
    dias_merito_dispensa = PessoaVinculadaGestaoDiasMerito.objects.filter(Q(user_id=pk))

    situacao_diaria_dias_merito_dispensa = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user_id=pk) & (Q(artigo__codigo_artigo="LMER") | Q(artigo__codigo_artigo="DISP")))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET,
                                                                              queryset=dias_merito_dispensa)

    context = {
        'user': user,
        'dias_merito_dispensa': dias_merito_dispensa,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'situacao_diaria_dias_merito_dispensa': situacao_diaria_dias_merito_dispensa,
    }

    return render(request,
                  'gestao/comum/situacoes_diarias/gestao/individual/dias_merito_dispensa/lista_global.html',
                  context)







# Secretaria - Situação Diária - Individual - Gestão - Mérito/Dispensa - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_merito_dispensa_individual_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()

    user = get_object_or_404(User, id=pk)
    form = PessoaVinculadaGestaoDiasMeritoForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dia(s) de mérito/dispensa adicionados(s) com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_pessoas_vinculadas_gestao_merito_dispensa_individual", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/comum/situacoes_diarias/gestao/individual/dias_merito_dispensa/adicionar.html',
                  context)


# Secretaria - Situação Diária - Individual - Gestão - Mérito/Dispensa - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_merito_dispensa_individual_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    merito_dispensa = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk, user_id=pk)

    form = PessoaVinculadaGestaoDiasMeritoForm(request.POST or None, request.FILES or None, instance=merito_dispensa)

    form.fields["user"].disabled = True

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dia(s) de mérito/dispensa editado(s) com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_pessoas_vinculadas_gestao_merito_dispensa_individual", kwargs={'pk': pk}))

    context = {
        "user": user,
        "merito_dispensa": merito_dispensa,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render_situacao_acao(
        request, "_editar_concessao.html", context, area="em_secpes", individual=True,
        pasta="gestao/comum/situacoes_diarias/gestao/individual/dias_merito_dispensa/",
        titulo="Editar concess\u00e3o",
        voltar_url=reverse("em_secpes_pessoas_vinculadas_gestao_merito_dispensa_individual", kwargs={"pk": pk}),
    )


# Secretaria - Situação Diária - Individual - Gestão - Mérito/Dispensa - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_merito_dispensa_individual_apagar(request, pk=None, pkk=None):

    user = get_object_or_404(User, id=pk)
    merito_dispensa = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk, user_id=pk)

    if request.method == 'POST':
        merito_dispensa.delete()
        messages.success(request, 'Dia(s) de mérito/dispensa apagado(s) com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_pessoas_vinculadas_gestao_merito_dispensa_individual", kwargs={'pk': pk}))
    else:
        context = {
            "user": user,
            "merito_dispensa": merito_dispensa,
        }
    return render_situacao_acao(
        request, "_apagar_concessao.html", context, area="em_secpes", individual=True,
        pasta="gestao/comum/situacoes_diarias/gestao/individual/dias_merito_dispensa/",
        titulo="Apagar concess\u00e3o",
        voltar_url=reverse("em_secpes_pessoas_vinculadas_gestao_merito_dispensa_individual", kwargs={"pk": pk}),
    )












# MÉRITO

# Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    merito = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk)

    form = FecharRegistoMeritoDispensaForm(request.POST if request.method == "POST" else None, instance=merito)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save(update_fields=["fechado"])
        messages.success(request, 'Atualizado com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao", kwargs={'pk': pk, 'pkk': pkk}))

    context = {
        "user": user,
        **dados_verificacao_licenca(merito, pk, "merito"),
        "form": form,
    }

    return render(request,
                  'gestao/comum/situacoes_diarias/gestao/individual/dias_merito_dispensa/verificacao.html',
                  context)


# Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao_adicionar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk)

    form = SituacaoDiariaGestaoDiaMeritoForm(request.POST or None, request.FILES or None,
                                             initial={'user': pk, 'gestao_dia_merito': pkk})
    form.fields.pop("numero_dias", None)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Período adicionado com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao", kwargs={'pk': pk, 'pkk': pkk}))

    return render_adicionar_periodo(request, user, form, "merito")


# Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação - Autorizar/Verificar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao_autorizar_verificar(request, pk=None, pkk=None,
                                                                                    pkkk=None):
    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkkk)
        &
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkkk)
        &
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkkk)
        &
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
    )

    user = get_object_or_404(User, id=pk)
    merito = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk)
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkkk)
    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None, instance=situacao)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação autorizada/verificada com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao", kwargs={'pk': pk, 'pkk': pkk}))

    context = {
        "user": user,
        "merito": merito,
        "situacao": situacao,
        "form": form,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
    }

    return render_situacao_acao(request, "autorizar_verificar.html", context, area="em_secpes",
                                 pasta="gestao/comum/situacoes_diarias/gestao/individual/dias_merito_dispensa/merito/", titulo="Autorizar ou verificar per\u00edodo", individual=True, voltar_url=reverse("em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao", kwargs={"pk": pk, "pkk": pkk}))

# Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao_editar(request, pk=None, pkk=None, pkkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    merito = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk)
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkkk)

    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None, instance=situacao)

    form.fields.pop("numero_dias", None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao", kwargs={'pk': pk, 'pkk': pkk}))

    context = {
        "user": user,
        "merito": merito,
        "situacao": situacao,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render_situacao_acao(request, "_editar_periodo.html", context, area="em_secpes",
                                 pasta="gestao/comum/situacoes_diarias/gestao/individual/dias_merito_dispensa/", titulo="Editar per\u00edodo", individual=True, voltar_url=reverse("em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao", kwargs={"pk": pk, "pkk": pkk}))


# Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao_apagar(request, pk=None, pkk=None, pkkk=None):
    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
        &
        Q(id=pkkk)
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
        &
        Q(id=pkkk)
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
        &
        Q(id=pkkk)
    )

    user = get_object_or_404(User, id=pk)
    merito = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk)
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkkk)

    if request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Situação apagada com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao", kwargs={'pk': pk, 'pkk': pkk}))
    else:
        context = {
            "user": user,
            "merito": merito,
            "situacao": situacao,

            'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
            'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
            'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
        }
    return render_situacao_acao(request, "apagar.html", {**context, "apagar_periodo": True}, area="em_secpes", titulo="Apagar per\u00edodo", individual=True, voltar_url=reverse("em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao", kwargs={"pk": pk, "pkk": pkk}))
















# MÉRITO - FND

# Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    merito = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk)

    form = FecharRegistoMeritoDispensaForm(request.POST if request.method == "POST" else None, instance=merito)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save(update_fields=["fechado"])
        messages.success(request, 'Atualizado com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao", kwargs={'pk': pk, 'pkk': pkk}))

    context = {
        "user": user,
        **dados_verificacao_licenca(merito, pk, "merito_fnd"),
        "form": form,
    }

    return render(request,
                  'gestao/comum/situacoes_diarias/gestao/individual/dias_merito_dispensa/verificacao.html',
                  context)


# Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_adicionar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk)

    form = SituacaoDiariaGestaoDiaMeritoFNDForm(request.POST or None, request.FILES or None,
                                             initial={'user': pk, 'gestao_dia_merito': pkk})
    form.fields.pop("numero_dias", None)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Período adicionado com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao", kwargs={'pk': pk, 'pkk': pkk}))

    return render_adicionar_periodo(request, user, form, "merito_fnd")


# Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação - Autorizar/Verificar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_autorizar_verificar(request, pk=None, pkk=None,
                                                                                    pkkk=None):
    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkkk)
        &
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkkk)
        &
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkkk)
        &
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
    )

    user = get_object_or_404(User, id=pk)
    merito = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk)
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkkk)
    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None, instance=situacao)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação autorizada/verificada com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao", kwargs={'pk': pk, 'pkk': pkk}))

    context = {
        "user": user,
        "merito": merito,
        "situacao": situacao,
        "form": form,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
    }

    return render_situacao_acao(request, "autorizar_verificar.html", context, area="em_secpes",
                                 pasta="gestao/comum/situacoes_diarias/gestao/individual/dias_merito_dispensa/merito_fnd/", titulo="Autorizar ou verificar per\u00edodo", individual=True, voltar_url=reverse("em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao", kwargs={"pk": pk, "pkk": pkk}))

# Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_editar(request, pk=None, pkk=None, pkkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    merito = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk)
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkkk)

    form = SituacaoDiariaGestaoDiaMeritoFNDForm(request.POST or None, request.FILES or None, instance=situacao)

    form.fields.pop("numero_dias", None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao", kwargs={'pk': pk, 'pkk': pkk}))

    context = {
        "user": user,
        "merito": merito,
        "situacao": situacao,
        "form": form,
        "escolher_artigo": True,
        "feriados_anuais": feriados_anuais,
    }

    return render_situacao_acao(request, "_editar_periodo.html", context, area="em_secpes",
                                 pasta="gestao/comum/situacoes_diarias/gestao/individual/dias_merito_dispensa/", titulo="Editar per\u00edodo", individual=True, voltar_url=reverse("em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao", kwargs={"pk": pk, "pkk": pkk}))


# Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_apagar(request, pk=None, pkk=None, pkkk=None):
    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
        &
        Q(id=pkkk)
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
        &
        Q(id=pkkk)
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
        &
        Q(id=pkkk)
    )

    user = get_object_or_404(User, id=pk)
    merito = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk)
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkkk)

    if request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Situação apagada com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao", kwargs={'pk': pk, 'pkk': pkk}))
    else:
        context = {
            "user": user,
            "merito": merito,
            "situacao": situacao,

            'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
            'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
            'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
        }
    return render_situacao_acao(request, "apagar.html", {**context, "apagar_periodo": True}, area="em_secpes", titulo="Apagar per\u00edodo", individual=True, voltar_url=reverse("em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao", kwargs={"pk": pk, "pkk": pkk}))























# DISPENSA

# Secretaria - Situação Diária - Individual - Gestão - Dispensa - Verificação
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    dispensa = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk)

    form = FecharRegistoMeritoDispensaForm(request.POST if request.method == "POST" else None, instance=dispensa)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save(update_fields=["fechado"])
        messages.success(request, 'Atualizado com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao", kwargs={'pk': pk, 'pkk': pkk}))

    context = {
        "user": user,
        **dados_verificacao_licenca(dispensa, pk, "dispensa"),
        "form": form,
    }

    return render(request,
                  'gestao/comum/situacoes_diarias/gestao/individual/dias_merito_dispensa/verificacao.html',
                  context)


# Secretaria - Situação Diária - Individual - Gestão - Dispensa - Verificação - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao_adicionar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk)

    form = SituacaoDiariaGestaoDiaDispensaForm(request.POST or None, request.FILES or None,
                                               initial={'user': pk, 'gestao_dia_merito': pkk})
    form.fields.pop("numero_dias", None)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Período adicionado com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao", kwargs={'pk': pk, 'pkk': pkk}))

    return render_adicionar_periodo(request, user, form, "dispensa")


# Secretaria - Situação Diária - Individual - Gestão - Dispensa - Verificação - Autorizar/Verificar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao_autorizar_verificar(request, pk=None, pkk=None,
                                                                                      pkkk=None):
    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkkk)
        &
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkkk)
        &
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkkk)
        &
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
    )

    user = get_object_or_404(User, id=pk)
    dispensa = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk)
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkkk)
    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None, instance=situacao)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação autorizada/verificada com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao", kwargs={'pk': pk, 'pkk': pkk}))

    context = {
        "user": user,
        "dispensa": dispensa,
        "situacao": situacao,
        "form": form,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
    }

    return render_situacao_acao(request, "autorizar_verificar.html", context, area="em_secpes",
                                 pasta="gestao/comum/situacoes_diarias/gestao/individual/dias_merito_dispensa/dispensa/", titulo="Autorizar ou verificar per\u00edodo", individual=True, voltar_url=reverse("em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao", kwargs={"pk": pk, "pkk": pkk}))


# Secretaria - Situação Diária - Individual - Gestão - Dispensa - Verificação - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao_editar(request, pk=None, pkk=None, pkkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    dispensa = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk)
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkkk)

    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None, instance=situacao)

    form.fields.pop("numero_dias", None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao", kwargs={'pk': pk, 'pkk': pkk}))

    context = {
        "user": user,
        "dispensa": dispensa,
        "situacao": situacao,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render_situacao_acao(request, "_editar_periodo.html", context, area="em_secpes",
                                 pasta="gestao/comum/situacoes_diarias/gestao/individual/dias_merito_dispensa/", titulo="Editar per\u00edodo", individual=True, voltar_url=reverse("em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao", kwargs={"pk": pk, "pkk": pkk}))


# Secretaria - Situação Diária - Individual - Gestão - Dispensa - Verificação - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao_apagar(request, pk=None, pkk=None, pkkk=None):
    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
        &
        Q(id=pkkk)
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
        &
        Q(id=pkkk)
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
        &
        Q(id=pkkk)
    )

    user = get_object_or_404(User, id=pk)
    dispensa = get_object_or_404(PessoaVinculadaGestaoDiasMerito, id=pkk)
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkkk)

    if request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Situação apagada com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao", kwargs={'pk': pk, 'pkk': pkk}))
    else:
        context = {
            "user": user,
            "dispensa": dispensa,
            "situacao": situacao,

            'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
            'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
            'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
        }
    return render_situacao_acao(request, "apagar.html", {**context, "apagar_periodo": True}, area="em_secpes", titulo="Apagar per\u00edodo", individual=True, voltar_url=reverse("em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao", kwargs={"pk": pk, "pkk": pkk}))
