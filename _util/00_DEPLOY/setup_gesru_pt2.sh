#!/bin/bash

set -e

APP_NAME="gesru"
APP_DIR="/home/rtm/gesru"
PYTHON="/usr/bin/python3"

# ✅ Perguntar pelo IP do servidor
read -p "🌐 Introduz o IP que queres configurar para a aplicação (ex: 10.205.3.50): " IP_SERVER

echo "🚀 [Parte 2] Continuando o setup do $APP_NAME após restore da base de dados..."

# 1. Ativar ambiente virtual e garantir pasta correta
cd $APP_DIR
source venv/bin/activate

# 2. Instalar dependências
if [ -f "$APP_DIR/requirements.txt" ]; then
    echo "📦 Instalando pacotes do requirements.txt..."
    pip install -r requirements.txt
else
    echo "⚠️ AVISO: requirements.txt não encontrado. Instalando pacotes essenciais..."
    pip install django gunicorn psycopg2-binary
fi

# 3. Migrations e static files
echo "⚙️ Aplicando migrations e coletando static files..."
python manage.py migrate
python manage.py collectstatic --noinput

# 4. Corrigir permissões dos staticfiles
echo "🔧 Corrigindo permissões de staticfiles e diretórios pais..."

sudo chmod o+x /home
sudo chmod o+x /home/rtm
sudo chmod o+x /home/rtm/gesru
sudo chmod o+x /home/rtm/gesru/staticfiles
sudo chmod o+x /home/rtm/gesru/mediafiles

sudo chown -R rtm:www-data $APP_DIR/staticfiles
sudo find $APP_DIR/staticfiles -type d -exec chmod 755 {} \;
sudo find $APP_DIR/staticfiles -type f -exec chmod 644 {} \;

sudo chown -R rtm:www-data $APP_DIR/mediafiles
sudo find $APP_DIR/mediafiles -type d -exec chmod 755 {} \;
sudo find $APP_DIR/mediafiles -type f -exec chmod 644 {} \;

# 5. Criar serviço Gunicorn
echo "🛠️ Criando serviço systemd do Gunicorn..."
sudo tee /etc/systemd/system/${APP_NAME}.service > /dev/null <<EOF
[Unit]
Description=gunicorn daemon for ${APP_NAME}
After=network.target

[Service]
User=rtm
Group=www-data
WorkingDirectory=${APP_DIR}
ExecStart=${APP_DIR}/venv/bin/gunicorn --workers 3 --bind 127.0.0.1:8000 ${APP_NAME}.wsgi:application

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reexec
sudo systemctl daemon-reload
sudo systemctl start $APP_NAME
sudo systemctl enable $APP_NAME

# 6. Configurar Nginx com alias correto
echo "🌐 Configurando Nginx para servir a aplicação..."

sudo tee /etc/nginx/sites-available/${APP_NAME} > /dev/null <<EOF
server {
    listen 80;
    server_name ${IP_SERVER};

    location = /favicon.ico { access_log off; log_not_found off; }

    location /staticfiles/ {
        alias ${APP_DIR}/staticfiles/;
    }

    location /mediafiles/ {
        alias ${APP_DIR}/mediafiles/;
    }

    location / {
        include proxy_params;
        proxy_pass http://127.0.0.1:8000;
    }
}
EOF

sudo ln -sf /etc/nginx/sites-available/${APP_NAME} /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx

# 7. Permissões finais
echo "🔐 Ajustando permissões gerais da aplicação..."
sudo chown -R rtm:www-data ${APP_DIR}
sudo chmod -R 775 ${APP_DIR}

# 8. Finalização
echo
echo "✅ [PARTE 2 CONCLUÍDA] Aplicação $APP_NAME implantada com sucesso!"
echo "🌍 Acede via navegador: http://${IP_SERVER}"
echo "📦 Para reiniciar: sudo systemctl restart ${APP_NAME}"
echo "🧾 Logs Gunicorn: journalctl -u ${APP_NAME} -f"
echo
echo "🔁 Caso precises de alterar o IP mais tarde, edita este ficheiro:"
echo "   sudo nano /etc/nginx/sites-available/${APP_NAME}"
echo "👉 Altera a linha: server_name ..."
