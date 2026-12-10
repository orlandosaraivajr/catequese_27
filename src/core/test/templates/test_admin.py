"""O admin não deve revelar que o site usa Django."""
import re
from http import HTTPStatus

from django.conf import settings
from django.shortcuts import resolve_url as r
from django.test import TestCase

from core.test.acessos import logar


class AdminSemMarcaDjangoTest(TestCase):
    def test_login_do_admin_nao_mostra_django(self):
        resp = self.client.get(r('admin:login'))
        self.assertEqual(resp.status_code, HTTPStatus.OK)
        self.assertNotContains(resp, 'Django')
        self.assertContains(resp, 'Paróquia Nossa Senhora Aparecida')

    def test_index_do_admin_nao_mostra_django(self):
        logar(self.client, 'admin', is_staff=True, is_superuser=True)
        resp = self.client.get(r('admin:index'))
        self.assertEqual(resp.status_code, HTTPStatus.OK)
        self.assertNotContains(resp, 'Django')


class AdminUrlTest(TestCase):
    def test_admin_no_endereco_configurado(self):
        self.assertEqual(r('admin:index'), f'/{settings.ADMIN_URL}')


class LoginUrlTest(TestCase):
    """@login_required do Django leva ao login do site, não ao do admin."""

    def test_login_url_e_o_da_coordenacao(self):
        self.assertEqual(settings.LOGIN_URL, 'core:coordenacao')


class AdminNomesTest(TestCase):
    """Painel do admin com nomes em português, sem o sufixo "model"."""

    def setUp(self):
        logar(self.client, 'admin', is_staff=True, is_superuser=True)
        self.resp = self.client.get(r('admin:index'))

    def test_app_se_chama_sistema_inscricoes(self):
        self.assertContains(self.resp, 'Sistema Inscrições')
        self.assertNotContains(self.resp, '>Core<')

    def test_sem_sufixo_model(self):
        textos = re.findall(r'>([^<>]+)<', self.resp.content.decode())
        self.assertFalse([t for t in textos if re.search(r'\bmodels?\b', t, re.I)])

    def test_nomes_das_tabelas(self):
        for nome in ['Catequese Adulto', 'Catequese Infantil', 'Coroinhas', 'Crisma', 'MEJ',
                     'Noivos', 'Sementinha', 'Turmas Catequese Adulto', 'Turmas Catequese Infantil',
                     'Turmas Crisma', 'Turmas MEJ', 'Turmas Sementinha']:
            with self.subTest(nome=nome):
                self.assertContains(self.resp, f'>{nome}</a>')
