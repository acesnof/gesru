from django.apps import AppConfig


class SeuAppNameConfig(AppConfig):
    name = 'modulos.gestao'

    def ready(self):
        import modulos.gestao.signals
