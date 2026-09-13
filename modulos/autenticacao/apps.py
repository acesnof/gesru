from django.apps import AppConfig


class AutenticacaoConfig(AppConfig):
    name = 'modulos.autenticacao'

    def ready(self):
        """Regista o modelo de utilizador nas alterações auditadas."""
        from django.contrib.auth import get_user_model
        from auditlog.registry import auditlog

        auditlog.register(
            get_user_model(),
            exclude_fields=['password'],
            m2m_fields={'groups', 'user_permissions'},
        )
