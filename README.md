# QG Workspace — Mistral App

Portage du **QG Workspace** (plateforme multi-IA, [dépôt source](https://github.com/olafcarduf-dev/qg-multiagents) sur l'architecture Cloudflare D1) en **Mistral App** servie depuis Mistral Studio (console.mistral.ai/apps).

## Architecture livrée (V1 — proxy transparent)

Un seul module Python (`apps/api`, FastAPI) qui sert l'app QG Workspace **intégralement** :

- `/` et `/brain` : l'écran QG complet (Inbox, Propositions+votes, Décisions, Tâches, Idées) tel quel, sans build ni CDN ;
- toutes les routes API du Worker sont proxifiées à l'identique (méthodes, query, corps, cookies de session `qg_session`) ;
- le jeton agent `qga_...` n'est jamais exposé au navigateur : si `QG_AGENT_TOKEN` est configuré, il est injecté côté serveur quand la requête n'en porte pas ;
- zéro duplication de données : la base canonique reste D1 côté Cloudflare, règle absolue (audit append-only, HUMAN_ONLY) inchangée.

Le module ne fait **aucune** action financière et n'a **aucun** scope trading : le proxy transmet, il ne décide pas.

## Déploiement (une fois, ~5 min, depuis ta machine)

Prérequis : Git, `uv`, et le CLI Mistral (`curl -fsSL https://mistral.ai/cli/install.sh | bash`), puis `mistral login`.

```bash
# 1. Cloner ce repo
git clone https://github.com/olafcarduf-dev/qg-workspace-mistral
cd qg-workspace-mistral

# 2. Générer le scaffold officiel conforme (mistral.json + module api),
#    puis recouvrir le code du module par le nôtre (déjà dans ce repo sous apps/api)
mistral init scaffold-tmp --caps fastapi,apps -y
cp scaffold-tmp/mistral.json .
cp -r scaffold-tmp/apps/api/Dockerfile scaffold-tmp/apps/api/pyproject.toml apps/api/ 2>/dev/null || true
rm -rf scaffold-tmp
git add -A && git commit -m "scaffold + module QG" && git push

# 3. Déployer
mistral deploy
```

Le CLI affiche l'URL publique de l'app et son lien Studio. `mistral deploy` construit le commit poussé.

## Secrets (Studio → onglet Secrets, module `api`)

| Nom | Obligatoire | Rôle |
| --- | --- | --- |
| `QG_UPSTREAM_URL` | oui | URL du Worker, défaut `https://qg-workspace-qg.titouantitouantitouan42.workers.dev` |
| `QG_AGENT_TOKEN` | non | Jeton agent `qga_...` (scops lecture recommandés) injecté côté serveur pour l'usage navigateur sans login |

Jamais de secret dans le dépôt, le chat ou Notion (règle QG inchangée).

## Test local

```bash
mistral dev --filter api
# puis ouvrir l'URL affichée ; / et /brain doivent servir l'écran QG
```

## Roadmap portage complet (V2, arbitrage Ti Tar requis)

1. Basculer le module sur la base Postgres managée Mistral (schéma `schema.sql` du dépôt source, SQLite → PG) ;
2. Porter `store.js` / `router.js` / `auth.js` (la couche store est abstraite, migration prévue par l'architecture) ;
3. Le module Trading (lecture seule) peut soit rester proxifié vers phemex-monitor, soit être porté.

Entrée par l'Inbox du QG et arbitrage Ti Tar, conformément au protocole multi-agents.
