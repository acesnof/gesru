#!/bin/bash

set -e

USER="rtm"
FTP_CONF="/etc/vsftpd.conf"
FTP_CONF_BACKUP="/etc/vsftpd.conf_orig"
POLKIT_FILE="/etc/polkit-1/localauthority.conf.d/02-allow-colord.conf"

echo "🚀 Iniciando configuração de FTP e Acesso Remoto..."

# ---------------- FTP ----------------
echo "📦 Instalando vsftpd (FTP)..."
sudo apt-get update
sudo apt-get install vsftpd -y

echo "🔁 Backup do ficheiro de configuração original..."
sudo mv $FTP_CONF $FTP_CONF_BACKUP || true

echo "✍️ Escrevendo nova configuração do vsftpd..."
sudo tee $FTP_CONF > /dev/null <<EOF
listen=NO
listen_ipv6=YES
anonymous_enable=NO
local_enable=YES
write_enable=YES
local_umask=022
dirmessage_enable=YES
use_localtime=YES
xferlog_enable=YES
connect_from_port_20=YES
chroot_local_user=YES
secure_chroot_dir=/var/run/vsftpd/empty
pam_service_name=vsftpd
rsa_cert_file=/etc/ssl/certs/ssl-cert-snakeoil.pem
rsa_private_key_file=/etc/ssl/private/ssl-cert-snakeoil.key
ssl_enable=NO
pasv_enable=Yes
pasv_min_port=10000
pasv_max_port=10100
allow_writeable_chroot=YES
user_sub_token=$USER
local_root=/home/$USER
EOF

echo "🔓 Configurando firewall para FTP (portas 20, 21, 10000-10100)..."
sudo ufw allow from any to any port 20,21,10000:10100 proto tcp

echo "🚀 Reiniciando o serviço vsftpd..."
sudo systemctl restart vsftpd
sudo systemctl enable vsftpd

echo "🛠️ Garantindo permissões para FTP no diretório da aplicação..."
sudo chown $USER:$USER /home/$USER/gesru

# ---------------- ACESSO REMOTO (XRDP) ----------------
echo "🖥️ Instalando XRDP (acesso remoto)..."
sudo apt install xrdp -y
sudo apt install xserver-xorg-core -y
sudo apt install xorgxrdp -y

echo "🧩 Escrevendo configuração do polkit para permitir acesso XRDP..."
sudo tee $POLKIT_FILE > /dev/null <<EOF
polkit.addRule(function(action, subject) {
    if ((action.id == "org.freedesktop.color-manager.create-device" ||
         action.id == "org.freedesktop.color-manager.create-profile" ||
         action.id == "org.freedesktop.color-manager.delete-device" ||
         action.id == "org.freedesktop.color-manager.delete-profile" ||
         action.id == "org.freedesktop.color-manager.modify-device" ||
         action.id == "org.freedesktop.color-manager.modify-profile") &&
         subject.isInGroup("$USER"))
    {
        return polkit.Result.YES;
    }
});
EOF

echo "🔓 Liberando a porta 3389 no firewall (Remote Desktop)..."
sudo ufw allow 3389/tcp

echo "🔁 Reiniciando e ativando XRDP..."
sudo systemctl restart xrdp
sudo systemctl enable xrdp

# ---------------- FINAL ----------------
echo
echo "✅ FTP e Acesso Remoto configurados com sucesso!"
echo "📂 Acede ao FTP com um cliente (ex: FileZilla) na porta 21"
echo "🖥️ Acede remotamente com o Remote Desktop (RDP) para IP da máquina: $(hostname -I | awk '{print $1}')"
