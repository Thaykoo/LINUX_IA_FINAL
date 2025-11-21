#!/bin/bash
# Créer dossiers et documents de test dans Nextcloud

NC_URL="https://nextcloud.local"
USER="testuser"
PASS="UserTest2026"

echo "📁 Création de la structure de dossiers..."

# Créer les dossiers
curl -s -k -u $USER:$PASS -X MKCOL "$NC_URL/remote.php/dav/files/$USER/IA-RAG/" 2>/dev/null
curl -s -k -u $USER:$PASS -X MKCOL "$NC_URL/remote.php/dav/files/$USER/IA-RAG/Docs-Nextcloud/" 2>/dev/null
curl -s -k -u $USER:$PASS -X MKCOL "$NC_URL/remote.php/dav/files/$USER/IA-RAG/Docs-Nextcloud/comptes-rendus/" 2>/dev/null
curl -s -k -u $USER:$PASS -X MKCOL "$NC_URL/remote.php/dav/files/$USER/IA-RAG/Docs-Nextcloud/docs-techniques/" 2>/dev/null
curl -s -k -u $USER:$PASS -X MKCOL "$NC_URL/remote.php/dav/files/$USER/IA-RAG/Docs-Nextcloud/procedures/" 2>/dev/null
curl -s -k -u $USER:$PASS -X MKCOL "$NC_URL/remote.php/dav/files/$USER/IA-RAG/Docs-Nextcloud/syntheses/" 2>/dev/null

echo "✅ Dossiers créés"
echo ""
echo "📄 Création des documents..."

# 1. Compte-rendu réunion sécurité (TXT)
cat > /tmp/cr_securite_2024.txt << 'EOFTXT'
COMPTE-RENDU DE RÉUNION - SÉCURITÉ INFORMATIQUE
Date: 15 novembre 2024
Participants: Direction IT, RSSI, Responsables Systèmes

ORDRE DU JOUR:
1. Audit de sécurité annuel
2. Mise à jour politique de mots de passe
3. Plan de conformité RGPD
4. Migration infrastructure cloud

DÉCISIONS PRISES:

DÉCISION 1 - POLITIQUE MOTS DE PASSE (PRIORITÉ HAUTE)
- Mise en œuvre obligatoire de l'authentification multi-facteurs (MFA) pour tous les comptes administrateurs d'ici le 31 décembre 2024
- Changement obligatoire des mots de passe tous les 90 jours
- Longueur minimale: 12 caractères avec complexité (majuscules, minuscules, chiffres, caractères spéciaux)
- Utilisation d'un gestionnaire de mots de passe recommandée

DÉCISION 2 - CONFORMITÉ RGPD
- Audit complet des données personnelles stockées dans tous les systèmes
- Mise en place d'un registre de traitement des données avant fin janvier 2025
- Formation obligatoire RGPD pour tous les employés manipulant des données personnelles
- Nomination d'un DPO (Data Protection Officer)

DÉCISION 3 - SAUVEGARDES ET REPRISE D'ACTIVITÉ
- Implémentation d'une stratégie de sauvegarde 3-2-1 (3 copies, 2 supports différents, 1 hors site)
- Test de restauration trimestriel obligatoire
- Plan de reprise d'activité (PRA) à documenter avant mars 2025

DÉCISION 4 - MIGRATION CLOUD
- Migration progressive vers infrastructure cloud sécurisée (Azure/AWS)
- Chiffrement de bout en bout pour toutes les données sensibles
- Audit de sécurité externe avant mise en production

DÉCISION 5 - FORMATION ET SENSIBILISATION
- Campagne de sensibilisation au phishing pour tous les employés
- Sessions de formation trimestrielles sur les bonnes pratiques de sécurité
- Simulation d'attaques de phishing pour tester la vigilance

ACTIONS À SUIVRE:
- RSSI: Rédiger la nouvelle politique de mots de passe (échéance: 30/11/2024)
- Direction IT: Évaluer les solutions MFA du marché (échéance: 15/12/2024)
- DPO: Établir le registre de traitement RGPD (échéance: 31/01/2025)
- Responsable Systèmes: Mettre en place les sauvegardes 3-2-1 (échéance: 15/12/2024)

PROCHAINE RÉUNION: 15 janvier 2025
EOFTXT

curl -s -k -u $USER:$PASS -T /tmp/cr_securite_2024.txt "$NC_URL/remote.php/dav/files/$USER/IA-RAG/Docs-Nextcloud/comptes-rendus/cr_securite_2024.txt"
echo "  ✅ Compte-rendu sécurité uploadé"

# 2. Documentation technique (Markdown)
cat > /tmp/doc_architecture_rag.md << 'EOFMD'
# Architecture RAG - Documentation Technique

## Vue d'ensemble

Ce document décrit l'architecture du système RAG (Retrieval-Augmented Generation) mis en place pour interroger les documents Nextcloud.

## Composants principaux

### 1. Nextcloud (Stockage documentaire)
- **Rôle**: Stockage centralisé des documents
- **API**: WebDAV pour accès programmatique
- **Authentification**: Basic Auth (testuser/UserTest2026)
- **Dossier principal**: `/IA-RAG/Docs-Nextcloud`

### 2. ChromaDB (Base vectorielle)
- **Type**: Base de données vectorielle persistante
- **Backend**: DuckDB + Parquet
- **Collection**: `nextcloud_docs`
- **Embeddings**: all-MiniLM-L6-v2 (SentenceTransformers)

### 3. Pipeline d'indexation

**Étapes**:
1. Connexion Nextcloud via NextcloudConnector
2. Scan récursif du dossier `/IA-RAG/Docs-Nextcloud`
3. Téléchargement des fichiers (PDF, DOCX, TXT, MD)
4. Extraction du texte (PyPDF2, python-docx)
5. Chunking (taille: 500 caractères, overlap: 50)
6. Génération des embeddings (SentenceTransformers)
7. Stockage dans ChromaDB avec métadonnées:
   - filename
   - path
   - chunk_index
   - timestamp

### 4. Pipeline de requêtage

**Étapes**:
1. Requête utilisateur en langage naturel
2. Génération d'embedding de la requête
3. Recherche de similarité dans ChromaDB (top 5 résultats)
4. Récupération des chunks pertinents
5. Synthèse de la réponse (avec citations des sources)

## Spécifications techniques

### Formats supportés
- PDF: extraction via PyPDF2
- DOCX: extraction via python-docx
- TXT/MD: lecture directe UTF-8

### Performances
- Temps d'indexation: ~2s par document (dépend de la taille)
- Temps de requête: <1s pour 1000 documents
- Taille mémoire: ~500MB pour 10000 chunks

### Sécurité
- Communications HTTPS avec Nextcloud
- Authentification requise pour tous les accès
- Pas de stockage de credentials en clair (variables d'environnement)

## Architecture réseau

```
┌─────────────┐      WebDAV       ┌──────────────┐
│  Nextcloud  │◄─────────────────►│ RAG Indexer  │
└─────────────┘                   └──────┬───────┘
                                         │
                                         ▼
                                  ┌──────────────┐
                                  │  ChromaDB    │
                                  │  (Vectoriel) │
                                  └──────┬───────┘
                                         │
                                         ▼
                                  ┌──────────────┐
                                  │ RAG Query    │
                                  └──────┬───────┘
                                         │
                                         ▼
                                  ┌──────────────┐
                                  │   LLM/User   │
                                  └──────────────┘
```

## Utilisation

### Indexation
```bash
python3 rag_index_nextcloud.py --path "/IA-RAG/Docs-Nextcloud"
```

### Requête
```bash
python3 rag_query_nextcloud.py "Quelles sont les décisions de sécurité ?"
```

## Maintenance

- **Réindexation**: Recommandée quotidiennement ou après ajout de documents
- **Nettoyage**: Suppression de l'ancienne collection avant réindexation
- **Backup**: Sauvegarder le dossier `chroma_nextcloud_db`

## Limitations connues

- Extraction PDF imparfaite pour documents complexes
- Pas de OCR pour images/scans
- Pas de déduplication de chunks similaires
- Pas de gestion des versions de documents

## Évolutions futures

1. Support OCR pour documents scannés
2. Déduplication intelligente
3. Mise à jour incrémentale (delta sync)
4. Interface web pour requêtes
5. Support d'autres formats (XLSX, PPTX)
EOFMD

curl -s -k -u $USER:$PASS -T /tmp/doc_architecture_rag.md "$NC_URL/remote.php/dav/files/$USER/IA-RAG/Docs-Nextcloud/docs-techniques/doc_architecture_rag.md"
echo "  ✅ Documentation technique uploadée"

# 3. Procédure (TXT)
cat > /tmp/procedure_sauvegarde.txt << 'EOFPROC'
PROCÉDURE DE SAUVEGARDE - SYSTÈME RAG NEXTCLOUD

VERSION: 1.0
DATE: 21 novembre 2024
RESPONSABLE: Équipe Infrastructure

OBJECTIF:
Cette procédure décrit les étapes pour effectuer une sauvegarde complète du système RAG et Nextcloud.

FRÉQUENCE: Quotidienne (automatisée via cron)

COMPOSANTS À SAUVEGARDER:

1. BASE DE DONNÉES NEXTCLOUD (PostgreSQL)
   Commande:
   docker exec nextcloud-postgres pg_dump -U nextcloud nextcloud > /backup/nextcloud_db_$(date +%Y%m%d).sql
   
   Rétention: 30 jours
   Emplacement: /backup/db/

2. FICHIERS NEXTCLOUD
   Commande:
   docker cp nextcloud-app:/var/www/html/data /backup/nextcloud_data_$(date +%Y%m%d)
   
   Rétention: 7 jours (fichiers), 30 jours (base de données uniquement)
   Emplacement: /backup/data/

3. BASE VECTORIELLE CHROMADB
   Commande:
   tar -czf /backup/chromadb_$(date +%Y%m%d).tar.gz ./chroma_nextcloud_db/
   
   Rétention: 14 jours
   Emplacement: /backup/chromadb/

4. CONFIGURATION DOCKER
   Fichiers à sauvegarder:
   - docker-compose.yml
   - nginx/nginx.conf
   - nginx/conf.d/*
   - litellm_config/config.yaml
   
   Commande:
   tar -czf /backup/config_$(date +%Y%m%d).tar.gz docker-compose.yml nginx/ litellm_config/
   
   Rétention: 90 jours

PROCÉDURE DE RESTAURATION:

1. Arrêter les services:
   docker compose down

2. Restaurer la base de données:
   docker compose up -d postgres
   cat /backup/nextcloud_db_YYYYMMDD.sql | docker exec -i nextcloud-postgres psql -U nextcloud nextcloud

3. Restaurer les fichiers:
   docker cp /backup/nextcloud_data_YYYYMMDD nextcloud-app:/var/www/html/data

4. Restaurer ChromaDB:
   tar -xzf /backup/chromadb_YYYYMMDD.tar.gz

5. Redémarrer tous les services:
   docker compose up -d

6. Vérifier l'intégrité:
   - Accéder à Nextcloud: https://nextcloud.local
   - Tester une requête RAG: python3 rag_query_nextcloud.py "test"

TESTS DE RESTAURATION:
Fréquence: Mensuel
Prochaine date: 15 décembre 2024

CONTACTS D'URGENCE:
- Administrateur Système: admin@example.com
- Responsable Sécurité: security@example.com
- Support 24/7: +33 1 23 45 67 89

NOTES IMPORTANTES:
- Toujours vérifier l'espace disque disponible avant sauvegarde
- Les sauvegardes sont chiffrées avec GPG (clé: backup@example.com)
- Copie hors site quotidienne vers serveur distant via rsync
- Alertes configurées en cas d'échec de sauvegarde

CONFORMITÉ:
Cette procédure est conforme aux exigences RGPD et à la politique de sécurité de l'entreprise.
EOFPROC

curl -s -k -u $USER:$PASS -T /tmp/procedure_sauvegarde.txt "$NC_URL/remote.php/dav/files/$USER/IA-RAG/Docs-Nextcloud/procedures/procedure_sauvegarde.txt"
echo "  ✅ Procédure sauvegarde uploadée"

# Nettoyer les fichiers temporaires
rm -f /tmp/cr_securite_2024.txt /tmp/doc_architecture_rag.md /tmp/procedure_sauvegarde.txt

echo ""
echo "✅ Tous les documents ont été créés dans Nextcloud!"
echo ""
echo "📂 Structure créée:"
echo "  IA-RAG/"
echo "  └── Docs-Nextcloud/"
echo "      ├── comptes-rendus/"
echo "      │   └── cr_securite_2024.txt"
echo "      ├── docs-techniques/"
echo "      │   └── doc_architecture_rag.md"
echo "      ├── procedures/"
echo "      │   └── procedure_sauvegarde.txt"
echo "      └── syntheses/ (vide, pour les générations)"
echo ""
