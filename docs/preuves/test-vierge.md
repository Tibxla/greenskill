# Test d’installation vierge

Test du plugin de `Tibxla/greenskill` le 03/12/2026 à 20:42:52 CET (Europe/Paris).

- Claude Code : 2.1.335 (Claude Code)
- Commit installé, vérifié sur `origin/main` : `04ee4a9469f10551ce233d9288a0e50490b3f5c1`
- Code de sortie de l’évaluation : 0

## Commandes depuis le projet vierge et sortie de l’installation

```console
$ claude --version
Code de sortie : 0
$ claude plugin marketplace add Tibxla/greenskill --json
Code de sortie : 0
Marketplace ajoutée : greenskill
$ claude plugin install greenskill@greenskill --json
Code de sortie : 0
Plugin installé : greenskill@greenskill | Portée : user
$ claude plugin list --json
Code de sortie : 0
Plugin : greenskill@greenskill | Version : 1.0.0 | Portée : user | Activé : oui
$ claude plugin eval greenskill@greenskill --ablation with-without --runs 1 --threshold 1 --scaffold --allow-tools Edit Write --no-publish --trust-plugin -j 4 --output-dir ../resultats --json ../comparaison.json
Code de sortie : 0
```

## Résultats

Chaque bras effectue un essai. Un score de 1 compte comme réussite.
La colonne « Déclenché » reprend le verdict du contrôle `declenchement` avec plugin.

| Cas | Score avec plugin | Score sans plugin | Déclenché |
|---|---:|---:|---|
| `cs-archive-par-lot` | 1 | 1 | oui |
| `cs-manifeste` | 1 | 1 | oui |
| `cs-solde-des-comptes` | 1 | 1 | oui |
| `java-flux-tamponne` | 1 | 0 | oui |
| `java-inventaire-texte` | 1 | 1 | oui |
| `java-validateur-de-lot` | 1 | 1 | oui |
| `py-controle-des-acces` | 1 | 1 | oui |
| `py-export-et-suivi` | 1 | 1 | oui |
| `py-fragments-a-la-demande` | 1 | 0 | oui |
| `ts-copie-des-codes` | 1 | 1 | oui |
| `ts-fiches-par-page` | 1 | 0 | oui |
| `ts-rapport-mensuel` | 1 | 1 | oui |

- Cas évalués : 12
- Réussites avec plugin : 12/12
- Réussites sans plugin : 9/12
- Déclenchements : 12/12
