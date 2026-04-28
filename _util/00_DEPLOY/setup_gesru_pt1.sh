#!/bin/bash

set -e

APP_NAME="gesru"
APP_DIR="/home/rtm/gesru"
PYTHON="/usr/bin/python3"
PG_DB_NAME="gesru_db"
PG_USER="admin"
PG_PASSWORD="esi2019rt##"
PG_POSTGRES_PASSWORD="esi2019rt##"

echo "🚀 [Parte 1] Setup inicial para $APP_NAME em $APP_DIR"

# 1. Atualizar e instalar pacotes base
echo "📦 Atualizando sistema e instalando pacotes..."
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3-pip python3-venv python3-dev \
                    libpq-dev nginx curl ca-certificates gnupg2 \
                    postgresql postgresql-contrib

# 2. Instalar pgAdmin Desktop
echo "🧠 Instalando pgAdmin Desktop..."
sudo apt install curl gnupg2 -y
curl https://www.pgadmin.org/static/packages_pgadmin_org.pub | sudo gpg --dearmor -o /usr/share/keyrings/pgadmin.gpg
echo "deb [signed-by=/usr/share/keyrings/pgadmin.gpg] https://ftp.postgresql.org/pub/pgadmin/pgadmin4/apt/$(lsb_release -cs) pgadmin4 main" | sudo tee /etc/apt/sources.list.d/pgadmin4.list
sudo apt update
sudo apt install -y pgadmin4-desktop

# 3. Criar e ativar ambiente virtual
echo "🐍 Criando ambiente virtual..."
cd $APP_DIR
$PYTHON -m venv venv
source venv/bin/activate
pip install --upgrade pip

# 4. PostgreSQL: redefinir senha e criar utilizador e base de dados
echo "🐘 Configurando PostgreSQL..."
sudo -u postgres psql <<EOF
ALTER USER postgres WITH PASSWORD '${PG_POSTGRES_PASSWORD}';

DO
\$do\$
BEGIN
   IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = '${PG_USER}') THEN
      CREATE ROLE ${PG_USER} LOGIN PASSWORD '${PG_PASSWORD}';
   END IF;
END
\$do\$;

CREATE DATABASE ${PG_DB_NAME} OWNER ${PG_USER};
GRANT ALL PRIVILEGES ON DATABASE ${PG_DB_NAME} TO ${PG_USER};
EOF

# 5. Instruções de pausa manual
echo
echo "🛑 [PARTE 1 CONCLUÍDA] Agora precisas restaurar a base de dados manualmente:"
echo "👉 Abre o pgAdmin Desktop"
echo "   - Conecta-te como user: admin"
echo "   - Seleciona a base de dados: ${PG_DB_NAME}"
echo "   - Faz o RESTORE via GUI"
echo
echo "▶️ Quando terminares o restore, executa o script: ./setup_gesru_pt2.sh"
