# VoidX Setup

Script Python (discord.py 2.x) qui met en place la vérification des nouveaux membres sur un serveur Discord. Il s'exécute une fois, configure le serveur, puis s'arrête.

## Ce que fait le script

1. Crée le rôle `✅ Verified` (sans permission globale de voir les salons).
2. Crée le salon vocal `🔊 Verification`.
3. Masque les salons publics aux membres non vérifiés et les ouvre au rôle `✅ Verified`. Les salons déjà privés restent privés.
4. Laisse le salon du règlement lisible par tous, en lecture seule, et y publie le règlement avec un bouton qui mène au salon vocal de vérification.
5. Propose de donner le rôle `✅ Verified` aux membres déjà présents (sauf le compte de test).
6. Vérifie avec un compte de test quels salons restent visibles pour un membre non vérifié.

La validation finale reste manuelle : un modérateur parle au nouveau membre dans le salon vocal, puis lui donne le rôle.

## Prérequis

- Python 3.8 ou plus
- discord.py 2.x
- Activer **Server Members Intent** dans le Discord Developer Portal
- Le bot doit avoir les permissions **Manage Roles** et **Manage Channels**
- Dans les paramètres du serveur, placer le rôle du bot au-dessus du rôle `✅ Verified`

## Utilisation

```
pip install -r requirements.txt
python voidx_setup.py
```

Le script demande, au lancement : le token du bot, l'ID du serveur, l'ID du salon du règlement et l'ID d'un compte de test. Le token est saisi à l'exécution et n'est jamais enregistré dans le code.

## Attention

Le script modifie les permissions de tout le serveur. À essayer d'abord sur un serveur de test.

## Contexte

Projet personnel réalisé pour la communauté VoidX, développé sous Android avec Pydroid 3. Il est complété par le bot [VoidX Live Monitor](../voidx-live-monitor).

© 2026 Ali Loghmi. Tous droits réservés.
