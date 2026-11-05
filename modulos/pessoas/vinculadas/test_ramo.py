from django.core.exceptions import ValidationError
from django.test import SimpleTestCase

from modulos.administracao.forms import PessoaVinculadaIdentificacaoForm as AdminForm
from modulos.administracao.forms_lista_global import IdentificacaoListaGlobalForm
from modulos.gestao.forms import (
    PessoaVinculadaIdentificacaoForm,
    PessoaVinculadaIdentificacaoSecPesForm,
    PessoaVinculadaIdentificacaoSFForm,
)
from modulos.pessoas.vinculadas.models import PessoaVinculadaIdentificacao


class RamoTests(SimpleTestCase):
    def test_default_and_allowed_values(self):
        self.assertEqual(PessoaVinculadaIdentificacao().ramo, 'Exército')
        field = PessoaVinculadaIdentificacao._meta.get_field('ramo')
        for ramo in ('Marinha', 'Exército', 'Força Aérea'):
            with self.subTest(ramo=ramo):
                self.assertEqual(field.clean(ramo, None), ramo)
        for ramo in ('', 'Outro'):
            with self.subTest(ramo=ramo), self.assertRaises(ValidationError):
                field.clean(ramo, None)

    def test_identification_forms_offer_all_branches(self):
        for form_class in (
            AdminForm, PessoaVinculadaIdentificacaoForm,
            PessoaVinculadaIdentificacaoSecPesForm,
            PessoaVinculadaIdentificacaoSFForm, IdentificacaoListaGlobalForm,
        ):
            with self.subTest(form=form_class.__name__):
                form = form_class()
                self.assertEqual(form['ramo'].value(), 'Exército')
                for ramo in ('Marinha', 'Exército', 'Força Aérea'):
                    self.assertEqual(form.fields['ramo'].clean(ramo), ramo)
                self.assertTrue(form.fields['ramo'].required)
        campos = [campo for _, _, grupo in IdentificacaoListaGlobalForm.grupos for campo in grupo]
        self.assertIn('ramo', campos)
