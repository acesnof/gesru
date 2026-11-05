from types import SimpleNamespace

from django import forms
from django.contrib.admin.sites import AdminSite
from django.template import Context, Template
from django.test import RequestFactory, SimpleTestCase

from modulos.administracao.admin import PostosCategoriasCivisAdmin
from modulos.administracao.ficha_individual import _campos_registo
from modulos.administracao.models import PostosCategoriasCivis
from modulos.pessoas.vinculadas.models import PessoaVinculadaIdentificacao


class PostosMarinhaTests(SimpleTestCase):
    def setUp(self):
        self.posto = PostosCategoriasCivis(
            pk=1, abreviatura='CAP', extenso='Capitão',
            equiv_marinha_abreviatura='1TEN',
            equiv_marinha_extenso='Primeiro-tenente',
        )

    def test_designation_depends_on_person_branch(self):
        for ramo, abreviatura, extenso in (
            ('Marinha', '1TEN', 'Primeiro-tenente'),
            ('Exército', 'CAP', 'Capitão'),
            ('Força Aérea', 'CAP', 'Capitão'),
        ):
            with self.subTest(ramo=ramo):
                ident = PessoaVinculadaIdentificacao(ramo=ramo, posto_categoria_civil=self.posto)
                self.assertEqual(ident.posto_abreviatura, abreviatura)
                self.assertEqual(ident.posto_extenso, extenso)

    def test_missing_equivalent_falls_back_independently(self):
        self.posto.equiv_marinha_abreviatura = ' '
        self.assertEqual(self.posto.designacao_para_ramo('Marinha'), 'CAP')
        self.assertEqual(self.posto.designacao_para_ramo('Marinha', extenso=True), 'Primeiro-tenente')
        self.posto.equiv_marinha_extenso = None
        self.assertEqual(self.posto.designacao_para_ramo('Marinha', extenso=True), 'Capitão')
        ident = PessoaVinculadaIdentificacao(ramo='Marinha')
        self.assertEqual(ident.posto_abreviatura, '')
        self.assertEqual(ident.posto_extenso, '')

    def test_general_choices_always_use_army_rank(self):
        self.assertEqual(str(self.posto).strip(), 'CAP')
        for field_class in (forms.ModelChoiceField, forms.ModelMultipleChoiceField):
            with self.subTest(field=field_class.__name__):
                field = field_class(queryset=PostosCategoriasCivis.objects.none())
                self.assertEqual(field.label_from_instance(self.posto).strip(), 'CAP')

    def test_admin_form_includes_optional_equivalents(self):
        admin = PostosCategoriasCivisAdmin(PostosCategoriasCivis, AdminSite())
        request = RequestFactory().get('/')
        request.user = SimpleNamespace(has_perm=lambda *args: True)
        form = admin.get_form(request)()
        for field in ('equiv_marinha_abreviatura', 'equiv_marinha_extenso'):
            self.assertIn(field, form.fields)
            self.assertFalse(form.fields[field].required)
            self.assertIn(field, admin.list_display)
            self.assertIn(field, admin.search_fields)

    def test_template_and_individual_record_use_person_branch(self):
        ident = PessoaVinculadaIdentificacao(ramo='Marinha', posto_categoria_civil=self.posto)
        template = Template('{{ identificacao.posto_abreviatura }} / {{ identificacao.posto_extenso }}')
        self.assertEqual(template.render(Context({'identificacao': ident})), '1TEN / Primeiro-tenente')
        campos = _campos_registo(ident)
        self.assertIn({'label': 'Posto/Categoria Civil', 'valor': '1TEN', 'url': '', 'emergencia': False}, campos)
