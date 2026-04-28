from django import forms
from .models_cv19 import *
from gesru import settings


class CV19_SituacaoEfetivosForm(forms.ModelForm):
    class Meta:
        model = CV19_SituacaoEfetivos
        fields = [
            "data_hora",
            "nr_oficiais_existencias",
            "nr_oficiais_cv19",
            "nr_oficiais_dl10a",
            "nr_oficiais_licenca",
            "nr_oficiais_diligencia",
            "nr_oficiais_disp_ueo",
            "nr_oficiais_domicilio",
            "nr_sargentos_existencias",
            "nr_sargentos_cv19",
            "nr_sargentos_dl10a",
            "nr_sargentos_licenca",
            "nr_sargentos_diligencia",
            "nr_sargentos_disp_ueo",
            "nr_sargentos_domicilio",
            "nr_pracas_existencias",
            "nr_pracas_cv19",
            "nr_pracas_dl10a",
            "nr_pracas_licenca",
            "nr_pracas_diligencia",
            "nr_pracas_disp_ueo",
            "nr_pracas_domicilio",
            "nr_civis_existencias",
            "nr_civis_cv19",
            "nr_civis_dl10a",
            "nr_civis_licenca",
            "nr_civis_diligencia",
            "nr_civis_disp_ueo",
            "nr_civis_domicilio",
        ]

        widgets = {
            'data_hora': forms.DateTimeInput(attrs={'autocomplete': 'off', 'class': 'data_hora'}),

            'nr_oficiais_existencias': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_oficiais_cv19': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_oficiais_dl10a': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_oficiais_licenca': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_oficiais_diligencia': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_oficiais_disp_ueo': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_oficiais_domicilio': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_sargentos_existencias': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_sargentos_cv19': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_sargentos_dl10a': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_civis_existencias': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_pracas_existencias': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_sargentos_licenca': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_sargentos_diligencia': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_sargentos_disp_ueo': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_sargentos_domicilio': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_pracas_cv19': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_pracas_dl10a': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_pracas_licenca': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_pracas_diligencia': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_pracas_disp_ueo': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_pracas_domicilio': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_civis_cv19': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_civis_dl10a': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_civis_licenca': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_civis_diligencia': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_civis_disp_ueo': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_civis_domicilio': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
        }


class CV19_ReforcosForm(forms.ModelForm):
    class Meta:
        model = CV19_Reforcos
        fields = [
            "data_hora",
            "nr_oficiais",
            "nr_sargentos",
            "nr_pracas",
            "nr_civis",
        ]

        widgets = {
            'data_hora': forms.DateTimeInput(attrs={'autocomplete': 'off', 'class': 'data_hora'}),

            'nr_oficiais': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '25', 'value': '0'}),
            'nr_sargentos': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '25', 'value': '0'}),
            'nr_pracas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '25', 'value': '0'}),
            'nr_civis': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '25', 'value': '0'}),
        }


class CV19_CedenciasForm(forms.ModelForm):
    class Meta:
        model = CV19_Cedencias
        fields = [
            "data_hora",
            "nr_oficiais",
            "nr_sargentos",
            "nr_pracas",
            "nr_civis",
        ]

        widgets = {
            'data_hora': forms.DateTimeInput(attrs={'autocomplete': 'off', 'class': 'data_hora'}),

            'nr_oficiais': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '25', 'value': '0'}),
            'nr_sargentos': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '25', 'value': '0'}),
            'nr_pracas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '25', 'value': '0'}),
            'nr_civis': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '25', 'value': '0'}),
        }


class CV19_SituacaoCondutoresForm(forms.ModelForm):
    class Meta:
        model = CV19_SituacaoCondutores
        fields = [
            "data_hora",
            "nr_cat_b_ueo",
            "nr_cat_c_ueo",
            "nr_cat_c_e_ueo",
            "nr_cat_d_ueo",
            "nr_cat_adr_ueo",
            "nr_cat_b_domicilio",
            "nr_cat_c_domicilio",
            "nr_cat_c_e_domicilio",
            "nr_cat_d_domicilio",
            "nr_cat_adr_domicilio",
            "observacoes",
        ]

        widgets = {
            'data_hora': forms.DateTimeInput(attrs={'autocomplete': 'off', 'class': 'data_hora'}),

            'nr_cat_b_ueo': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '7', 'value': '0'}),
            'nr_cat_c_ueo': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '7', 'value': '0'}),
            'nr_cat_c_e_ueo': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '7', 'value': '0'}),
            'nr_cat_d_ueo': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '7', 'value': '0'}),
            'nr_cat_adr_ueo': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '7', 'value': '0'}),
            'nr_cat_b_domicilio': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '7', 'value': '0'}),
            'nr_cat_c_domicilio': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '7', 'value': '0'}),
            'nr_cat_c_e_domicilio': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '7', 'value': '0'}),
            'nr_cat_d_domicilio': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '7', 'value': '0'}),
            'nr_cat_adr_domicilio': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '7', 'value': '0'}),
            'observacoes': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: left; padding-left: 5px;', 'size': '95'}),
        }


class CV19_ExistenciasForm(forms.ModelForm):
    class Meta:
        model = CV19_Existencias
        fields = [
            "data_hora",
            "nr_disp_aloj",
            "nr_disp_camas_cmp",
            "nr_disp_cobertores",
            "nr_disp_cozinha_cmp",
            "nr_disp_geradores",
            "nr_disp_saco_cama",
            "nr_disp_viat_admin",
            "nr_disp_viat_tc_lig",
            "nr_disp_viat_tc_med",
            "nr_disp_viat_tc_pes",
            "nr_disp_viat_tp",
            "nr_tendas_op",
            "nr_tendas_v_op",
            "nr_d_disp_aloj",
            "nr_d_disp_camas_cmp",
            "nr_d_disp_cobertores",
            "nr_d_disp_cozinha_cmp",
            "nr_d_disp_geradores",
            "nr_d_disp_saco_cama",
            "nr_d_disp_viat_admin",
            "nr_d_disp_viat_tc_lig",
            "nr_d_disp_viat_tc_med",
            "nr_d_disp_viat_tc_pes",
            "nr_d_disp_viat_tp",
            "nr_d_tendas_op",
            "nr_d_tendas_v_op",
            "carac_disp_aloj",
            "carac_disp_camas_cmp",
            "carac_disp_cobertores",
            "carac_disp_cozinha_cmp",
            "carac_disp_geradores",
            "carac_disp_saco_cama",
            "carac_disp_viat_admin",
            "carac_disp_viat_tc_lig",
            "carac_disp_viat_tc_med",
            "carac_disp_viat_tc_pes",
            "carac_disp_viat_tp",
            "carac_tendas_op",
            "carac_tendas_v_op",

            "dos_cl1_def",
            "dos_cl1_disp",
            "dos_w",
            "dos_emergencia_def",
            "dos_emergencia_disp",
            "dos_cl3_gasoleo",
            "dos_cl3_gas_def",
            "dos_cl3_gas_disp",

        ]

        widgets = {
            'data_hora': forms.DateTimeInput(attrs={'autocomplete': 'off', 'class': 'data_hora'}),

            'nr_disp_aloj': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_disp_camas_cmp': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_disp_cobertores': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_disp_cozinha_cmp': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_disp_geradores': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_disp_saco_cama': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_disp_viat_admin': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_disp_viat_tc_lig': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_disp_viat_tc_med': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_disp_viat_tc_pes': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_disp_viat_tp': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_tendas_op': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_tendas_v_op': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),

            'nr_d_disp_aloj': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_d_disp_camas_cmp': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_d_disp_cobertores': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_d_disp_cozinha_cmp': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_d_disp_geradores': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_d_disp_saco_cama': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_d_disp_viat_admin': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_d_disp_viat_tc_lig': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_d_disp_viat_tc_med': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_d_disp_viat_tc_pes': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_d_disp_viat_tp': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_d_tendas_op': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),
            'nr_d_tendas_v_op': forms.TextInput(attrs={'size': '5', 'style': 'text-align:center', 'value': '0'}),

            'carac_disp_aloj': forms.TextInput(attrs={'size': '50', 'style': 'padding-left: 5px'}),
            'carac_disp_camas_cmp': forms.TextInput(attrs={'size': '50', 'style': 'padding-left: 5px'}),
            'carac_disp_cobertores': forms.TextInput(attrs={'size': '50', 'style': 'padding-left: 5px'}),
            'carac_disp_cozinha_cmp': forms.TextInput(attrs={'size': '50', 'style': 'padding-left: 5px'}),
            'carac_disp_geradores': forms.TextInput(attrs={'size': '50', 'style': 'padding-left: 5px'}),
            'carac_disp_saco_cama': forms.TextInput(attrs={'size': '50', 'style': 'padding-left: 5px'}),
            'carac_disp_viat_admin': forms.TextInput(attrs={'size': '50', 'style': 'padding-left: 5px'}),
            'carac_disp_viat_tc_lig': forms.TextInput(attrs={'size': '50', 'style': 'padding-left: 5px'}),
            'carac_disp_viat_tc_med': forms.TextInput(attrs={'size': '50', 'style': 'padding-left: 5px'}),
            'carac_disp_viat_tc_pes': forms.TextInput(attrs={'size': '50', 'style': 'padding-left: 5px'}),
            'carac_disp_viat_tp': forms.TextInput(attrs={'size': '50', 'style': 'padding-left: 5px'}),
            'carac_tendas_op': forms.TextInput(attrs={'size': '50', 'style': 'padding-left: 5px'}),
            'carac_tendas_v_op': forms.TextInput(attrs={'size': '50', 'style': 'padding-left: 5px'}),

            'dos_cl1_def': forms.TextInput(attrs={'size': '10', 'style': 'text-align:center', 'value': '0'}),
            'dos_cl1_disp': forms.TextInput(attrs={'size': '10', 'style': 'text-align:center', 'value': '0'}),
            'dos_w': forms.TextInput(attrs={'size': '10', 'style': 'text-align:center', 'value': '0'}),
            'dos_emergencia_def': forms.TextInput(attrs={'size': '10', 'style': 'text-align:center', 'value': '0'}),
            'dos_emergencia_disp': forms.TextInput(attrs={'size': '10', 'style': 'text-align:center', 'value': '0'}),
            'dos_cl3_gasoleo': forms.TextInput(attrs={'size': '10', 'style': 'text-align:center', 'value': '0'}),
            'dos_cl3_gas_def': forms.TextInput(attrs={'size': '10', 'style': 'text-align:center', 'value': '0'}),
            'dos_cl3_gas_disp': forms.TextInput(attrs={'size': '10', 'style': 'text-align:center', 'value': '0'}),
        }


class CV19_RecursosEmpenhadosForm(forms.ModelForm):
    class Meta:
        model = CV19_RecursosEmpenhados
        fields = [
            "data_hora",

            "entidade_apoiada",
            "efetivo",
            "local",
            "ueo_apoiante",
            "tipo_apoio",

            "nr_racao_combate",
            "nr_sacos_cama",
            "nr_tendas",
            "nr_burros_mato",
            "nr_camas",
            "nr_mat_cl_8",
            "nr_viaturas",
        ]

        widgets = {
            'data_hora': forms.DateTimeInput(attrs={'autocomplete': 'off', 'class': 'data_hora'}),

            'entidade_apoiada': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '25'}),
            'efetivo': forms.TextInput(attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '25'}),
            'local': forms.TextInput(attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '25'}),
            'ueo_apoiante': forms.TextInput(attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '25'}),
            'tipo_apoio': forms.TextInput(attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '25'}),

            'nr_racao_combate': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '5', 'value': '0'}),
            'nr_sacos_cama': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '5', 'value': '0'}),
            'nr_tendas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '5', 'value': '0'}),
            'nr_burros_mato': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '5', 'value': '0'}),
            'nr_camas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '5', 'value': '0'}),
            'nr_mat_cl_8': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '5', 'value': '0'}),
            'nr_viaturas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '5', 'value': '0'}),
        }


# CASERNAS
class CV19_ServicoCasernasForm(forms.ModelForm):
    class Meta:
        model = CV19_ServicoCasernas
        fields = [
            "data_hora",
            "nr_oficiais",
            "nr_sargentos",
            "nr_pracas",
            "nr_civis",
            "nr_oficiais_reserva",
            "nr_sargentos_reserva",
            "nr_pracas_reserva",
            "nr_civis_reserva",
        ]

        widgets = {
            'data_hora': forms.DateTimeInput(attrs={'autocomplete': 'off', 'class': 'data_hora'}),

            'nr_oficiais': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_sargentos': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_pracas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_civis': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_oficiais_reserva': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_sargentos_reserva': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_pracas_reserva': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_civis_reserva': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
        }


class CV19_MaterialClasseVIIIForm(forms.ModelForm):
    class Meta:
        model = CV19_MaterialClasseVIII
        fields = [
            "data_hora",
            "nr_luvas",
            "nr_masc_cirug",
            "nr_masc_ffp2",
            "nr_prot_botas",
            "nr_batas_desc",
            "nr_toucas",
            "nr_oculos",
            "nr_desinf_500ml",
            "nr_sacos_res_hosp_t3",
            "nr_compressas",
            "nr_pastilhas",
            "nr_alcool_70",

            "nr_con_luvas",
            "nr_con_masc_cirug",
            "nr_con_masc_ffp2",
            "nr_con_prot_botas",
            "nr_con_batas_desc",
            "nr_con_toucas",
            "nr_con_oculos",
            "nr_con_desinf_500ml",
            "nr_con_sacos_res_hosp_t3",
            "nr_con_compressas",
            "nr_con_pastilhas",
            "nr_con_alcool_70",

            "nr_rec_luvas",
            "nr_rec_masc_cirug",
            "nr_rec_masc_ffp2",
            "nr_rec_prot_botas",
            "nr_rec_batas_desc",
            "nr_rec_toucas",
            "nr_rec_oculos",
            "nr_rec_desinf_500ml",
            "nr_rec_sacos_res_hosp_t3",
            "nr_rec_compressas",
            "nr_rec_pastilhas",
            "nr_rec_alcool_70",

            "nr_me_luvas",
            "nr_me_masc_cirug",
            "nr_me_masc_ffp2",
            "nr_me_prot_botas",
            "nr_me_batas_desc",
            "nr_me_toucas",
            "nr_me_oculos",
            "nr_me_desinf_500ml",
            "nr_me_sacos_res_hosp_t3",
            "nr_me_compressas",
            "nr_me_pastilhas",

            "nr_me_con_luvas",
            "nr_me_con_masc_cirug",
            "nr_me_con_masc_ffp2",
            "nr_me_con_prot_botas",
            "nr_me_con_batas_desc",
            "nr_me_con_toucas",
            "nr_me_con_oculos",
            "nr_me_con_desinf_500ml",
            "nr_me_con_sacos_res_hosp_t3",
            "nr_me_con_compressas",
            "nr_me_con_pastilhas",

            "nr_me_rec_luvas",
            "nr_me_rec_masc_cirug",
            "nr_me_rec_masc_ffp2",
            "nr_me_rec_prot_botas",
            "nr_me_rec_batas_desc",
            "nr_me_rec_toucas",
            "nr_me_rec_oculos",
            "nr_me_rec_desinf_500ml",
            "nr_me_rec_sacos_res_hosp_t3",
            "nr_me_rec_compressas",
            "nr_me_rec_pastilhas",
        ]

        widgets = {
            'data_hora': forms.DateTimeInput(attrs={'autocomplete': 'off', 'class': 'data_hora'}),

            'nr_luvas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_masc_cirug': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_masc_ffp2': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_prot_botas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_batas_desc': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_toucas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_oculos': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_desinf_500ml': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_sacos_res_hosp_t3': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_compressas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_pastilhas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_alcool_70': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),

            'nr_con_luvas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_con_masc_cirug': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_con_masc_ffp2': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_con_prot_botas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_con_batas_desc': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_con_toucas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_con_oculos': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_con_desinf_500ml': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_con_sacos_res_hosp_t3': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_con_compressas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_con_pastilhas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_con_alcool_70': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),

            'nr_rec_luvas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_rec_masc_cirug': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_rec_masc_ffp2': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_rec_prot_botas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_rec_batas_desc': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_rec_toucas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_rec_oculos': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_rec_desinf_500ml': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_rec_sacos_res_hosp_t3': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_rec_compressas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_rec_pastilhas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_rec_alcool_70': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),

            'nr_me_luvas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_masc_cirug': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_masc_ffp2': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_prot_botas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_batas_desc': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_toucas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_oculos': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_desinf_500ml': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_sacos_res_hosp_t3': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_compressas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_pastilhas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),

            'nr_me_con_luvas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_con_masc_cirug': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_con_masc_ffp2': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_con_prot_botas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_con_batas_desc': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_con_toucas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_con_oculos': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_con_desinf_500ml': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_con_sacos_res_hosp_t3': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_con_compressas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_con_pastilhas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),

            'nr_me_rec_luvas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_rec_masc_cirug': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_rec_masc_ffp2': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_rec_prot_botas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_rec_batas_desc': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_rec_toucas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_rec_oculos': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_rec_desinf_500ml': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_rec_sacos_res_hosp_t3': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_rec_compressas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
            'nr_me_rec_pastilhas': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '6', 'value': '0'}),
        }


class CV19_EmpenhamentosForm(forms.ModelForm):
    class Meta:
        model = CV19_Empenhamentos
        fields = [
            "data_hora",
            "data_hora_fim",
            "empenhamento",
            "empenhados",
            "destino",
        ]

        widgets = {
            'data_hora': forms.DateTimeInput(attrs={'autocomplete': 'off', 'class': 'data_hora'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off', 'class': 'data_hora'}),

            'empenhamento': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: left; padding-left: 5px', 'size': '35'}),
            'empenhados': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: left; padding-left: 5px', 'size': '35'}),
            'destino': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: left; padding-left: 5px', 'size': '35'}),
        }


class CV19_POCForm(forms.ModelForm):
    class Meta:
        model = CV19_POC
        fields = [
            "data_hora",
            "poc1_identificacao",
            "poc2_identificacao",
            "poc3_identificacao",
            "poc4_identificacao",
            "poc5_identificacao",
            "poc6_identificacao",
            "poc7_identificacao",
            "poc8_identificacao",
            "poc9_identificacao",
            "poc10_identificacao",
        ]

        widgets = {
            'data_hora': forms.DateTimeInput(attrs={'autocomplete': 'off', 'class': 'data_hora'}),

            'poc1_identificacao': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '65'}),
            'poc2_identificacao': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '65'}),
            'poc3_identificacao': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '65'}),
            'poc4_identificacao': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '65'}),
            'poc5_identificacao': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '65'}),
            'poc6_identificacao': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '65'}),
            'poc7_identificacao': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '65'}),
            'poc8_identificacao': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '65'}),
            'poc9_identificacao': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '65'}),
            'poc10_identificacao': forms.TextInput(
                attrs={'autocomplete': 'off', 'style': 'text-align: center', 'size': '65'}),

        }


class CV19_CamasOcupacoesExercitoForm(forms.ModelForm):
    posto = forms.ModelChoiceField(required=False, queryset=CV19_Postos.objects.filter(
        id__in=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22]), label='Posto')

    class Meta:
        model = CV19_CamasOcupacoes
        fields = [
            "cama",
            "data_hora_inicio",
            "data_hora_fim",
            "origem",
            "posto",
            "nome",
            "genero",
            "idade",
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'origem': forms.TextInput(attrs={'autocomplete': 'off', 'value': 'Exército'}),
        }


class CV19_CamasOcupacoesFAereaForm(forms.ModelForm):
    posto = forms.ModelChoiceField(required=False, queryset=CV19_Postos.objects.filter(
        id__in=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22]), label='Posto')

    class Meta:
        model = CV19_CamasOcupacoes
        fields = [
            "cama",
            "data_hora_inicio",
            "data_hora_fim",
            "origem",
            "posto",
            "nome",
            "genero",
            "idade",
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'origem': forms.TextInput(attrs={'autocomplete': 'off', 'value': 'FAérea'}),
        }


class CV19_CamasOcupacoesMarinhaForm(forms.ModelForm):
    posto = forms.ModelChoiceField(required=False, queryset=CV19_Postos.objects.filter(
        id__in=[23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43]), label='Posto')

    class Meta:
        model = CV19_CamasOcupacoes
        fields = [
            "cama",
            "data_hora_inicio",
            "data_hora_fim",
            "origem",
            "posto",
            "nome",
            "genero",
            "idade",
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'origem': forms.TextInput(attrs={'autocomplete': 'off', 'value': 'Marinha'}),
        }


class CV19_CamasOcupacoesGNRForm(forms.ModelForm):
    posto = forms.ModelChoiceField(required=False, queryset=CV19_Postos.objects.filter(id__in=[44]), label='Posto')

    class Meta:
        model = CV19_CamasOcupacoes
        fields = [
            "cama",
            "data_hora_inicio",
            "data_hora_fim",
            "origem",
            "posto",
            "nome",
            "genero",
            "idade",
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'origem': forms.TextInput(attrs={'autocomplete': 'off', 'value': 'GNR'}),
        }


class CV19_CamasOcupacoesPSPForm(forms.ModelForm):
    posto = forms.ModelChoiceField(required=False, queryset=CV19_Postos.objects.filter(id__in=[45]), label='Posto')

    class Meta:
        model = CV19_CamasOcupacoes
        fields = [
            "cama",
            "data_hora_inicio",
            "data_hora_fim",
            "origem",
            "posto",
            "nome",
            "genero",
            "idade",
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'origem': forms.TextInput(attrs={'autocomplete': 'off', 'value': 'PSP'}),
        }


class CV19_CamasOcupacoesGPForm(forms.ModelForm):
    posto = forms.ModelChoiceField(required=False, queryset=CV19_Postos.objects.filter(id__in=[46]), label='Posto')

    class Meta:
        model = CV19_CamasOcupacoes
        fields = [
            "cama",
            "data_hora_inicio",
            "data_hora_fim",
            "origem",
            "posto",
            "nome",
            "genero",
            "idade",
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'origem': forms.TextInput(attrs={'autocomplete': 'off', 'value': 'GP'}),
        }


class CV19_CamasOcupacoesCivilForm(forms.ModelForm):
    posto = forms.ModelChoiceField(required=False, queryset=CV19_Postos.objects.filter(id__in=[47]), label='Posto')

    class Meta:
        model = CV19_CamasOcupacoes
        fields = [
            "cama",
            "data_hora_inicio",
            "data_hora_fim",
            "origem",
            "posto",
            "nome",
            "genero",
            "idade",
        ]

        widgets = {
            'data_hora_inicio': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'data_hora_fim': forms.DateTimeInput(attrs={'autocomplete': 'off'}),
            'origem': forms.TextInput(attrs={'autocomplete': 'off', 'value': 'Civil-SNS'}),
        }


class CV19_ServicoCAMForm(forms.ModelForm):
    class Meta:
        model = CV19_ServicoCAM
        fields = [
            "data_hora",

            "check_chefe_servico_a",
            "chefe_servico_a",

            "check_enfermeiro_a",
            "enfermeiro_a",
            "check_enfermeiro_b",
            "enfermeiro_b",
            "check_enfermeiro_c",
            "enfermeiro_c",
            "check_enfermeiro_d",
            "enfermeiro_d",

            "check_socorrista_a",
            "socorrista_a",
            "check_socorrista_b",
            "socorrista_b",
            "check_socorrista_c",
            "socorrista_c",
            "check_socorrista_d",
            "socorrista_d",
            "check_socorrista_e",
            "socorrista_e",
            "check_socorrista_f",
            "socorrista_f",
        ]

        widgets = {
            'data_hora': forms.DateTimeInput(attrs={'autocomplete': 'off', 'class': 'data_hora'}),

            'check_chefe_servico_a': forms.CheckboxInput(attrs={'class': 'segunda option2-input checkbox'}),
            'chefe_servico_a': forms.TextInput(
                attrs={'class': 'form-control', 'style': 'border:none; background-color: transparent;',
                       'value': 'Maj Curado | 912569254', }),

            'check_enfermeiro_a': forms.CheckboxInput(attrs={'class': 'segunda option2-input checkbox'}),
            'enfermeiro_a': forms.TextInput(
                attrs={'class': 'form-control', 'style': 'border:none; background-color: transparent;',
                       'value': 'Ten Flores | 967851040'}),

            'check_enfermeiro_b': forms.CheckboxInput(attrs={'class': 'segunda option2-input checkbox'}),
            'enfermeiro_b': forms.TextInput(
                attrs={'class': 'form-control', 'style': 'border:none; background-color: transparent;',
                       'value': 'Ten Maravilha | 969349497'}),

            'check_enfermeiro_c': forms.CheckboxInput(attrs={'class': 'segunda option2-input checkbox'}),
            'enfermeiro_c': forms.TextInput(
                attrs={'class': 'form-control', 'style': 'border:none; background-color: transparent;',
                       'value': 'Ten Lebreiro | 919333696'}),

            'check_enfermeiro_d': forms.CheckboxInput(attrs={'class': 'segunda option2-input checkbox'}),
            'enfermeiro_d': forms.TextInput(
                attrs={'class': 'form-control', 'style': 'border:none; background-color: transparent;',
                       'value': '2Ten Westermann | 962781256'}),

            'check_socorrista_a': forms.CheckboxInput(attrs={'class': 'segunda option2-input checkbox'}),
            'socorrista_a': forms.TextInput(
                attrs={'class': 'form-control', 'style': 'border:none; background-color: transparent;',
                       'value': '1Cb L. Pereira | 912757818'}),

            'check_socorrista_b': forms.CheckboxInput(attrs={'class': 'segunda option2-input checkbox'}),
            'socorrista_b': forms.TextInput(
                attrs={'class': 'form-control', 'style': 'border:none; background-color: transparent;',
                       'value': '2Cb Ferreira | 931140797'}),

            'check_socorrista_c': forms.CheckboxInput(attrs={'class': 'segunda option2-input checkbox'}),
            'socorrista_c': forms.TextInput(
                attrs={'class': 'form-control', 'style': 'border:none; background-color: transparent;',
                       'value': 'Sold Luís | 901196938'}),

            'check_socorrista_d': forms.CheckboxInput(attrs={'class': 'segunda option2-input checkbox'}),
            'socorrista_d': forms.TextInput(
                attrs={'class': 'form-control', 'style': 'border:none; background-color: transparent;',
                       'value': 'Sold N. Pereira | 931991468'}),

            'check_socorrista_e': forms.CheckboxInput(attrs={'class': 'segunda option2-input checkbox'}),
            'socorrista_e': forms.TextInput(
                attrs={'class': 'form-control', 'style': 'border:none; background-color: transparent;',
                       'value': 'Sold Vieira | 919186927'}),

            'check_socorrista_f': forms.CheckboxInput(attrs={'class': 'segunda option2-input checkbox'}),
            'socorrista_f': forms.TextInput(
                attrs={'class': 'form-control', 'style': 'border:none; background-color: transparent;',
                       'value': 'Sold Freitas | 913678867'}),

        }


class CV19_FotosForm(forms.ModelForm):
    class Meta:
        model = CV19_Fotos
        fields = [
            "foto",
            "descricao",
        ]


class CV19_RelatosForm(forms.ModelForm):
    observacoes = forms.CharField(required=False,
                                  widget=forms.Textarea(attrs={'class': 'form-control', 'maxlength': '5000'}),
                                  label='Observações')
    data_suspeita = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                    widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                    label='Data da suspeita')
    data_confirmacao = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                       widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                       label='Data da confirmação')
    data_inicio_isolamento_social = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                                    widget=forms.DateInput(format='%d/%m/%Y',
                                                                           attrs={'autocomplete': 'off'}),
                                                    label='Data do início do isolamento social')
    data_recuperacao = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                       widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                       label='Data da recuperação')
    data_obito = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                 widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off'}),
                                 label='Data do óbito')
    infirmado = forms.BooleanField(required=False, widget=forms.CheckboxInput(), label='Infirmado')

    class Meta:
        model = CV19_Relatos
        fields = [
            "user",
            "distrito",
            "data_suspeita",
            "data_confirmacao",
            "data_inicio_isolamento_social",
            "local_isolamento_social",
            "data_recuperacao",
            "local_recuperacao",
            "data_obito",
            "medidas_tomadas_unidade_militar_civil",
            "observacoes",
        ]


class CV19_CasosForm(forms.ModelForm):
    LOCAL_ISOLAMENTO_SOCIAL = (
        ("", ""),
        ("Unidade", "Unidade"),
        ("Domicílio ", "Domicílio "),
        ("Outro", "Outro"),
    )
    ALTERACAO = (
        ("", ""),
        ("ALTERAÇÃO DE SITUAÇÃO ", "ALTERAÇÃO DE SITUAÇÃO "),
    )
    INDICACAO_CURSO = (
        ("", ""),
        ("8º CFGCPE", "8º CFGCPE"),
        ("9º CFGCPE", "9º CFGCPE"),
        ("4º CPCB", "4º CPCB"),
        ("IT-E", "IT-E"),
        ("CCNA R&S", "CCNA R&S"),
        ("CCNA-V", "CCNA-Voice"),
        ("MTA-WS", "MTA-WS"),
        ("MTA-SP", "MTA-ShPoint"),
        ("MSC-Pr", "MSC-Praças"),
        ("MOS", "MOfficeSpec"),
        ("Oper525", "Oper525"),
        ("CGSis525", "CGSis525"),
        ("OperBMS", "OperBMS"),
        ("ConfBMS", "ConfBMS"),
        ("OpGE", "OperadorGE"),
        ("FEGE", "FEGE"),
    )

    data_inicio_caso = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS,
                                       widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'style': 'width: 200px;'}),
                                       label='Início')
    data_fim_caso = forms.DateField(required=True, input_formats=settings.DATE_INPUT_FORMATS,
                                    widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'style': 'width: 200px;'}),
                                    label='Fim')
    data_situacao_final = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                          widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'style': 'width: 200px;'}),
                                          label='Data da Situação Final')

    data_suspeita = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                    widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'style': 'width: 200px;'}),
                                    label=False)
    data_confirmacao = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                       widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'style': 'width: 200px;'}),
                                       label=False)
    data_inicio_isolamento_social = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                                    widget=forms.DateInput(format='%d/%m/%Y',
                                                                           attrs={'autocomplete': 'off', 'style': 'width: 200px;'}),
                                                    label=False)
    data_recuperacao = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                       widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'style': 'width: 200px;'}),
                                       label=False)
    data_obito = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                 widget=forms.DateInput(format='%d/%m/%Y', attrs={'autocomplete': 'off', 'style': 'width: 200px;'}),
                                 label=False)
    distrito = forms.ModelChoiceField(queryset=Distritos.objects.all(), required=False,
                                      widget=forms.Select(attrs={'class': 'form-control'}), label=False)
    local_isolamento_social = forms.ChoiceField(choices=LOCAL_ISOLAMENTO_SOCIAL, required=False,
                                                widget=forms.Select(attrs={'class': 'form-control'}), label=False)
    alteracao = forms.ChoiceField(choices=ALTERACAO, required=False, widget=forms.Select(attrs={'class': 'form-control',
                                                                                                'style': 'font-size: 14px; font-weight: bold; color: rgba(255, 0, 0, 1); width: 300px;'}),
                                  label=False)
    indicacao_curso = forms.ChoiceField(choices=INDICACAO_CURSO, required=False,
                                        widget=forms.Select(attrs={'class': 'form-control'}), label=False)
    local_recuperacao = forms.CharField(required=False, label=False)
    medidas_tomadas_unidade_militar_civil = forms.CharField(required=False, label=False)
    observacoes = forms.CharField(required=False,
                                  widget=forms.Textarea(attrs={'class': 'form-control', 'maxlength': '5000'}),
                                  label=False)
    verificacao_btm = forms.BooleanField(required=False, widget=forms.CheckboxInput(), label='Verificado')
    verificacao_sois = forms.BooleanField(required=False, widget=forms.CheckboxInput(), label='Verificado')
    link = forms.CharField(required=False,
                                  widget=forms.TextInput(attrs={'class': 'form-control', 'maxlength': '5000'}),
                                  label=False)
    data_suspeito_validado = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                                    widget=forms.DateInput(format='%d/%m/%Y',
                                                                           attrs={'autocomplete': 'off', 'style': 'width: 200px;'}),
                                                    label=False)
    data_caso_infirmado = forms.DateField(required=False, input_formats=settings.DATE_INPUT_FORMATS,
                                                    widget=forms.DateInput(format='%d/%m/%Y',
                                                                           attrs={'autocomplete': 'off', 'style': 'width: 200px;'}),
                                                    label=False)

    class Meta:
        model = CV19_Casos
        fields = [
            "user",
            "caso",
            "caso_local",
            "data_inicio_caso",
            "data_fim_caso",
            "situacao_final",
            "data_situacao_final",
            "indicacao_curso",
            "alteracao",
            "distrito",
            "data_suspeita",
            "data_confirmacao",
            "data_inicio_isolamento_social",
            "local_isolamento_social",
            "data_recuperacao",
            "local_recuperacao",
            "medidas_tomadas_unidade_militar_civil",
            "observacoes",
            "verificacao_btm",
            "verificacao_sois",

            "link",
            "data_suspeito_validado",
            "data_caso_infirmado",
            "data_obito",
        ]
