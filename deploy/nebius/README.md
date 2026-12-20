# Déploiement sur la VM Nebius

Le navigateur accède à Nginx en HTTPS avec authentification HTTP. FastAPI dessert React et les outils documentaires via `127.0.0.1:8000`. Ollama écoute sur `127.0.0.1:11434` et charge `qwen2.5:7b-instruct-q4_K_M` à la première demande.

| Composant | Emplacement sur la VM |
|---|---|
| Application et bundle React | `/opt/smart-document-explorer/app` |
| Environnement Python | `/opt/smart-document-explorer/.venv` |
| Événements SQLite | `/var/lib/smart-document-explorer/analytics.sqlite3` |
| Application au démarrage | `smart-document-explorer.service` |
| Modèle au démarrage | `ollama.service` |
| Proxy et authentification | `nginx.service`, `/etc/nginx/smart-document.htpasswd` |
| Certificat IPv4 | Certbot et `smart-document-certificate.timer` |

## Utilisation et vérification

Démarrer la VM depuis la console Nebius, attendre l’état **Running**, puis ouvrir l’adresse HTTPS de l’application. Les services sont activés dans systemd. Le timer du certificat se déclenche au démarrage puis deux fois par jour. Après un arrêt de plusieurs jours, l’actualisation du certificat peut prendre un court délai une fois la VM reconnectée.

Le renouvellement du certificat sur une IPv4 nécessite que l’adresse configurée soit toujours rattachée à la VM et que le port 80 reçoive les requêtes de validation ACME. Pour un lien qui reste identique après un arrêt prolongé, la VM doit utiliser une IPv4 publique statique ou réservée. [Documentation réseau Nebius](https://docs.nebius.com/compute/virtual-machines/network#public-ip-addresses) · [Certificats IPv4 Let's Encrypt](https://letsencrypt.org/2026/03/11/shorter-certs-certbot)

Commandes de vérification à exécuter en SSH sur la VM.

```bash
systemctl is-active smart-document-explorer ollama nginx
systemctl list-timers smart-document-certificate.timer
curl --fail http://127.0.0.1:8000/api/health
ollama list
ollama ps
```

## Mise à jour

Compiler React localement avec `npm --prefix frontend run build`. Copier les sources de l’application, le bundle `frontend/dist`, le corpus, les prompts et les rapports utilisés par `/api/experiments` vers le dossier de l’application. Si les dépendances changent, les installer à partir de `requirements-react.txt` dans le venv de la VM. Redémarrer ensuite `smart-document-explorer.service`. La base SQLite est stockée en dehors des sources.

Les fichiers Nginx de ce dossier utilisent le marqueur `@PUBLIC_IP@`. Sur la VM, les deux fichiers de configuration ont été rendus avec l’adresse IPv4 de l’instance. Si l’adresse est remplacée, il faut rendre ces fichiers avec la nouvelle adresse et demander un certificat pour celle-ci. La configuration HTTP fournit le dossier de validation `/var/lib/smart-document-acme`.
