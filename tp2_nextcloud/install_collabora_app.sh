#!/bin/bash

# Script pour installer et configurer Collabora Online dans Nextcloud
echo "🔧 Installation et configuration de Collabora Online"
echo "=" * 60

# Variables
NEXTCLOUD_CONTAINER="nextcloud-app"
NEXTCLOUD_USER="www-data"

# 1. Installer l'app Collabora Online via occ
echo "📱 Installation de l'app Collabora Online..."
docker compose exec -u $NEXTCLOUD_USER $NEXTCLOUD_CONTAINER php occ app:install richdocuments

# 2. Activer l'app
echo "✅ Activation de l'app..."
docker compose exec -u $NEXTCLOUD_USER $NEXTCLOUD_CONTAINER php occ app:enable richdocuments

# 3. Configurer l'URL du serveur Collabora
echo "🔗 Configuration de l'URL Collabora..."
docker compose exec -u $NEXTCLOUD_USER $NEXTCLOUD_CONTAINER php occ config:app:set richdocuments wopi_url --value="https://nextcloud.local/"

# 4. Activer la découverte WOPI
echo "🔍 Activation de la découverte WOPI..."
docker compose exec -u $NEXTCLOUD_USER $NEXTCLOUD_CONTAINER php occ config:app:set richdocuments public_wopi_url --value="https://nextcloud.local/"

# 5. Configurer les types de fichiers supportés
echo "📄 Configuration des types de fichiers..."
docker compose exec -u $NEXTCLOUD_USER $NEXTCLOUD_CONTAINER php occ config:app:set richdocuments doc_format --value="ooxml"

# 6. Vérifier la configuration
echo "✅ Vérification de la configuration..."
docker compose exec -u $NEXTCLOUD_USER $NEXTCLOUD_CONTAINER php occ app:list | grep richdocuments

# 7. Redémarrer Nextcloud pour appliquer les changements
echo "🔄 Redémarrage de Nextcloud..."
docker compose restart nextcloud

# 8. Attendre que Nextcloud redémarre
echo "⏳ Attente du redémarrage..."
sleep 10

# 9. Vérifier l'état des services
echo "📊 Vérification de l'état des services..."
docker compose ps

echo ""
echo "✅ Installation terminée !"
echo ""
echo "🔧 Prochaines étapes:"
echo "1. Ouvrir https://nextcloud.local"
echo "2. Se connecter en tant qu'admin"
echo "3. Aller dans Paramètres > Administration > Collabora Online"
echo "4. Vérifier la configuration automatique"
echo "5. Tester l'ouverture d'un document .docx"