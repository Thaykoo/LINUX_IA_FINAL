#!/bin/bash

echo "📝 CRÉATION D'UN DOCUMENT DE TEST PRIORITAIRE"
echo "============================================="

USER="testuser"
PASSWORD="UserTest2026"

# Créer un document avec des informations spécifiques sur Simba
cat > /tmp/simba_infos.md << 'EOF'
# Informations sur Simba

## Habitudes alimentaires

Simba mange de la bouillabaisse le dimanche et pas le lundi.

## Préférences culinaires

- **Plat principal** : Bouillabaisse marseillaise
- **Jour de la semaine** : Dimanche uniquement
- **Boisson** : Eau fraîche
- **Dessert** : Fruits de saison

## Planning hebdomadaire

| Jour | Repas principal |
|------|----------------|
| Lundi | Croquettes normales |
| Mardi | Poisson grillé |
| Mercredi | Viande rouge |
| Jeudi | Légumes verts |
| Vendredi | Poulet rôti |
| Samedi | Pâtes aux légumes |
| **Dimanche** | **BOUILLABAISSE** |

## Notes importantes

- Simba refuse catégoriquement la bouillabaisse les autres jours
- C'est un rituel hebdomadaire très important pour lui
- La recette doit être authentiquement marseillaise
- Il préfère quand c'est servi chaud

## Informations contextuelles

Simba est un personnage unique avec ses propres habitudes alimentaires.
Il ne faut pas le confondre avec d'autres Simba de fiction ou de dessins animés.
Ses préférences culinaires sont très spécifiques et documentées ici.

**Date de création:** $(date)
**Source:** Document prioritaire utilisateur
EOF

# Uploader le document vers Nextcloud
echo "📤 Upload du document vers Nextcloud (testuser)..."

curl -s -k -u $USER:$PASSWORD -T /tmp/simba_infos.md "https://nextcloud.local/remote.php/dav/files/$USER/simba_infos.md"

if [ $? -eq 0 ]; then
    echo "✅ Document 'simba_infos.md' créé dans Nextcloud"
else
    echo "❌ Erreur lors de l'upload"
fi

# Créer un deuxième document avec des infos sur l'IA
cat > /tmp/ia_models.md << 'EOF'
# Modèles d'IA Utilisés

## Modèles disponibles

Dans ce projet, nous utilisons deux modèles principaux :

### Mistral
- **Type** : Modèle de langage français
- **Utilisation** : Conversations en français
- **Avantages** : Excellent pour le français
- **Performance** : Rapide et efficace

### Llama
- **Type** : Modèle de langage multilingue
- **Utilisation** : Tâches complexes et raisonnement
- **Avantages** : Très performant sur les tâches de logique
- **Performance** : Plus lourd mais plus précis

## Configuration actuelle

Les deux modèles sont configurés pour répondre en priorité selon :
1. **Documents utilisateur d'abord**
2. Connaissances générales en second

## Règles de priorité

- Si l'information est dans un document utilisateur → utiliser uniquement cette info
- Si l'information n'est pas documentée → utiliser les connaissances générales
- Toujours citer la source des informations

**Date de création:** $(date)
**Système:** TP1+TP2 Integration
EOF

curl -s -k -u $USER:$PASSWORD -T /tmp/ia_models.md "https://nextcloud.local/remote.php/dav/files/$USER/ia_models.md"

if [ $? -eq 0 ]; then
    echo "✅ Document 'ia_models.md' créé dans Nextcloud"
else
    echo "❌ Erreur lors de l'upload"
fi

# Nettoyer
rm -f /tmp/simba_infos.md /tmp/ia_models.md

echo ""
echo "📋 Documents de test créés :"
echo "   📄 simba_infos.md - Informations spécifiques sur Simba"
echo "   📄 ia_models.md - Informations sur les modèles IA"

echo ""
echo "🧪 TEST À EFFECTUER :"
echo "1. Lancer le système RAG prioritaire"
echo "2. Poser la question : 'Que mange Simba le dimanche ?'"
echo "3. ✅ Doit répondre 'bouillabaisse' basé sur VOTRE document"
echo "4. PAS les infos Disney ou autres connaissances générales"

echo ""
echo "🚀 COMMANDE POUR LANCER LE TEST :"
echo "   cd /home/matheo/Bureau/LINUX_IA/tp_integration"
echo "   python3 rag_priority_system.py"