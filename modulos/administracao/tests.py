from django.contrib.auth.models import Group, User
from django.test import TestCase, override_settings
from django.urls import reverse

from modulos.administracao.catalogos import CATALOGOS
from modulos.administracao.models import DependenciasInternas


@override_settings(
    PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"]
)
class AdministracaoCatalogosTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.grupo_admin = Group.objects.create(name="ADMIN Administradores")
        cls.grupo_utilizadores = Group.objects.create(
            name="ADMIN Adicionar Utilizadores"
        )
        cls.utilizador_admin = User.objects.create_user(
            username="admin_catalogos",
            password="teste",
        )
        cls.utilizador_admin.groups.add(cls.grupo_admin)
        cls.utilizador_limitado = User.objects.create_user(
            username="admin_utilizadores",
            password="teste",
        )
        cls.utilizador_limitado.groups.add(cls.grupo_utilizadores)

    def setUp(self):
        self.client.force_login(self.utilizador_admin)

    def test_dashboard_apresenta_os_treze_catalogos(self):
        response = self.client.get(reverse("administracao"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["catalogos_administracao"]), 13)
        self.assertContains(response, 'id="catalogos-admin"')
        self.assertContains(
            response,
            "Administração e gestão de dados da aplicação.",
        )
        self.assertNotContains(response, "<small class=\"m-l-sm\">Acessos</small>")

    def test_todos_os_catalogos_disponibilizam_lista_e_formulario(self):
        for slug in CATALOGOS:
            with self.subTest(slug=slug):
                response = self.client.get(
                    reverse("administracao_catalogo_lista", args=[slug]),
                    {"q": "teste"},
                )
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["slug"], slug)

                response = self.client.get(
                    reverse("administracao_catalogo_criar", args=[slug])
                )
                self.assertEqual(response.status_code, 200)
                self.assertIn("html", response.json())

    def test_criar_editar_e_eliminar_dependencia_interna(self):
        criar_url = reverse(
            "administracao_catalogo_criar",
            args=["dependencias-internas"],
        )
        response = self.client.post(
            criar_url,
            {
                "tipo": "Outros",
                "nome": "Gabinete de Teste",
                "observacoes": "Criado pelo teste",
                "ordem": 7,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
        objeto = DependenciasInternas.objects.get(nome="Gabinete de Teste")

        editar_url = reverse(
            "administracao_catalogo_editar",
            args=["dependencias-internas", objeto.pk],
        )
        response = self.client.post(
            editar_url,
            {
                "tipo": "Outros",
                "nome": "Gabinete Atualizado",
                "observacoes": "",
                "ordem": 8,
            },
        )
        self.assertEqual(response.status_code, 200)
        objeto.refresh_from_db()
        self.assertEqual(objeto.nome, "Gabinete Atualizado")
        self.assertEqual(objeto.ordem, 8)

        eliminar_url = reverse(
            "administracao_catalogo_eliminar",
            args=["dependencias-internas", objeto.pk],
        )
        response = self.client.post(eliminar_url)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            DependenciasInternas.objects.filter(pk=objeto.pk).exists()
        )

    def test_formulario_invalido_devolve_erros_sem_recarregar_pagina(self):
        response = self.client.post(
            reverse("administracao_catalogo_criar", args=["feriados"]),
            {},
        )

        self.assertEqual(response.status_code, 422)
        self.assertFalse(response.json()["success"])
        self.assertIn("catalogo-field-errors", response.json()["html"])

    def test_campos_de_viaturas_surgem_juntos_no_bloco_de_cartas(self):
        response = self.client.get(
            reverse("administracao_catalogo_criar", args=["cursos"])
        )
        html = response.json()["html"]

        self.assertEqual(
            html.count('name="carta_curso_viaturas"'),
            1,
        )
        self.assertEqual(
            html.count('name="ordenacao_carta_curso_viaturas"'),
            1,
        )
        self.assertIn("catalogo-driving-fields", html)
        self.assertIn("Cartas de condução", html)

    def test_utilizador_sem_grupo_admin_nao_acede_aos_endpoints(self):
        self.client.force_login(self.utilizador_limitado)

        response = self.client.get(
            reverse(
                "administracao_catalogo_lista",
                args=["dependencias-internas"],
            )
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn("/acesso_negado/", response.url)

    def test_catalogo_desconhecido_devolve_404(self):
        response = self.client.get(
            reverse("administracao_catalogo_lista", args=["inexistente"])
        )

        self.assertEqual(response.status_code, 404)

    def test_eliminacao_apenas_aceita_post(self):
        objeto = DependenciasInternas.objects.create(nome="Não eliminar")

        response = self.client.get(
            reverse(
                "administracao_catalogo_eliminar",
                args=["dependencias-internas", objeto.pk],
            )
        )

        self.assertEqual(response.status_code, 405)
        self.assertTrue(
            DependenciasInternas.objects.filter(pk=objeto.pk).exists()
        )
