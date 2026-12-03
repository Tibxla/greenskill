# Résultats du banc d’essai

Avant et après sont des moyennes. σ est le plus grand écart type des deux séries. Un tiret indique une valeur indisponible.

L’énergie estimée (J) est le temps CPU moyen (ms) × 8,125 / 1 000. On suppose une puissance constante par cœur en divisant l’enveloppe thermique de 65 W du processeur de référence par ses 8 cœurs. Ce modèle couvre uniquement le CPU. [Fiche technique AMD Ryzen 7 7700](https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-7-7700.html)

## csharp

| Cas piégé | Runtime | Ressource | Unité | Avant | Après | Gain (%) | σ | Répétitions | Statut | Énergie estimée avant (J) | Énergie estimée après (J) |
|---|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| cs-concatenation-chaine-boucle | .NET 10.0.15 (SDK 10.0.404) | cpu | ms | 825,283 | 393,861 | 52,276 | 22,345 | 7 | prouvée | 6,705 | 3,200 |
| cs-enumeration-linq-repetee | .NET 10.0.15 (SDK 10.0.404) | cpu | ms | 533,802 | 284,404 | 46,721 | 9,509 | 7 | prouvée | 4,337 | 2,311 |
| cs-materialisation-parcours-unique | .NET 10.0.15 (SDK 10.0.404) | memoire | Ko | 221424,571 | 33144,000 | 85,031 | 129,985 | 7 | prouvée | 2,094 | 3,430 |
| cs-ouverture-fichier-par-ligne | .NET 10.0.15 (SDK 10.0.404) | es | appels | 263210,000 | 21521,286 | 91,824 | 1,890 | 7 | prouvée | 7,541 | 2,109 |
| cs-recherche-lineaire-boucle | .NET 10.0.15 (SDK 10.0.404) | cpu | ms | 709,714 | 232,630 | 67,222 | 9,115 | 7 | prouvée | 5,766 | 1,890 |
| cs-requete-http-par-element | .NET 10.0.15 (SDK 10.0.404) | reseau | requêtes | 4099,000 | 820,000 | 79,995 | 0,000 | 7 | prouvée | 17,857 | 4,138 |

## java

| Cas piégé | Runtime | Ressource | Unité | Avant | Après | Gain (%) | σ | Répétitions | Statut | Énergie estimée avant (J) | Énergie estimée après (J) |
|---|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| java-appartenance-en-boucle | Java 25.0.5.1 | cpu | ms | 1886,741 | 282,346 | 85,035 | 66,026 | 7 | prouvée | 15,330 | 2,294 |
| java-entiers-emballes | Java 25.0.5.1 | memoire | Ko | 166448,000 | 67884,571 | 59,216 | 299,986 | 7 | prouvée | 6,142 | 2,230 |
| java-lecture-octet-par-octet | Java 25.0.5.1 | es | appels | 34321,286 | 1557,571 | 95,462 | 0,756 | 7 | prouvée | 2,611 | 2,509 |
| java-lignes-materialisees | Java 25.0.5.1 | memoire | Ko | 259670,857 | 168184,000 | 35,232 | 542,847 | 7 | prouvée | 3,944 | 2,937 |
| java-motif-recompile | Java 25.0.5.1 | cpu | ms | 842,457 | 550,019 | 34,713 | 133,354 | 7 | prouvée | 6,845 | 4,469 |
| java-requetes-unitaires | Java 25.0.5.1 | reseau | requêtes | 24,000 | 1,000 | 95,833 | 0,000 | 7 | prouvée | 4,270 | 3,750 |

## python

| Cas piégé | Runtime | Ressource | Unité | Avant | Après | Gain (%) | σ | Répétitions | Statut | Énergie estimée avant (J) | Énergie estimée après (J) |
|---|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| py-appartenance-liste-boucle | CPython 3.14.4 | cpu | ms | 864,267 | 281,795 | 67,395 | 7,496 | 7 | prouvée | 7,022 | 2,290 |
| py-calcul-pur-repete | CPython 3.14.4 | cpu | ms | 919,705 | 241,898 | 73,698 | 53,483 | 7 | prouvée | 7,473 | 1,965 |
| py-concatenation-chaine-boucle | CPython 3.14.4 | cpu | ms | 262,960 | 288,706 | -9,791 | 12,518 | 7 | non-prouvée | 2,137 | 2,346 |
| py-lecture-lignes-materialisees | CPython 3.14.4 | memoire | Ko | 155808,571 | 12128,000 | 92,216 | 144,222 | 7 | prouvée | 2,573 | 2,033 |
| py-relecture-fichier-invariant | CPython 3.14.4 | es | appels | 36526,000 | 532,000 | 98,544 | 0,000 | 7 | prouvée | 2,380 | 2,028 |
| py-requetes-http-unitaires | CPython 3.14.4 | reseau | requêtes | 2048,000 | 16,000 | 99,219 | 0,000 | 7 | prouvée | 4,943 | 1,970 |
| py-somme-liste-intermediaire | CPython 3.14.4 | memoire | Ko | 270133,714 | 9461,143 | 96,498 | 243,975 | 7 | prouvée | 2,793 | 2,008 |
| py-vidage-tampon-par-ligne | CPython 3.14.4 | es | appels | 28622,000 | 724,000 | 97,470 | 0,000 | 7 | prouvée | 2,244 | 1,991 |

## typescript

| Cas piégé | Runtime | Ressource | Unité | Avant | Après | Gain (%) | σ | Répétitions | Statut | Énergie estimée avant (J) | Énergie estimée après (J) |
|---|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| ts-accumulateur-recopie | Node 24.22.3 | cpu | ms | 1978,534 | 223,680 | 88,695 | 38,088 | 7 | prouvée | 16,076 | 1,817 |
| ts-copie-profonde-en-boucle | Node 24.22.3 | cpu | ms | 363,037 | 239,301 | 34,083 | 7,648 | 7 | prouvée | 2,950 | 1,944 |
| ts-ecouteur-apres-demontage | Node 24.22.3 | memoire | Ko | 460240,571 | 72756,000 | 84,192 | 557,179 | 7 | prouvée | 2,777 | 1,927 |
| ts-ecriture-ligne-par-ligne | Node 24.22.3 | es | appels | 144130,286 | 694,429 | 99,518 | 0,535 | 7 | prouvée | 3,489 | 1,884 |
| ts-fichier-entier-en-memoire | Node 24.22.3 | memoire | Ko | 266188,571 | 107047,429 | 59,785 | 382,298 | 7 | prouvée | 2,165 | 2,370 |
| ts-json-parse-repete | Node 24.22.3 | cpu | ms | 1147,408 | 238,038 | 79,254 | 13,272 | 7 | prouvée | 9,323 | 1,934 |
| ts-lecture-fichier-repetee | Node 24.22.3 | es | appels | 48127,571 | 131,571 | 99,727 | 0,535 | 7 | prouvée | 2,557 | 1,963 |
| ts-liste-rendue-en-entier | Node 24.22.3 | cpu | ms | 1005,213 | 334,666 | 66,707 | 65,388 | 7 | prouvée | 8,167 | 2,719 |
| ts-polling-page-masquee | Node 24.22.3 | reseau | requêtes | 960,000 | 480,000 | 50,000 | 0,000 | 7 | prouvée | 5,418 | 3,284 |
| ts-recherche-lineaire-en-boucle | Node 24.22.3 | cpu | ms | 2252,045 | 211,297 | 90,618 | 109,906 | 7 | prouvée | 18,298 | 1,717 |
| ts-regexp-dans-boucle | Node 24.22.3 | cpu | ms | 1079,975 | 218,940 | 79,727 | 40,773 | 7 | prouvée | 8,775 | 1,779 |
| ts-requete-identique | Node 24.22.3 | reseau | requêtes | 1152,000 | 384,000 | 66,667 | 0,000 | 7 | prouvée | 6,185 | 3,036 |
| ts-requetes-en-boucle | Node 24.22.3 | reseau | requêtes | 1440,000 | 240,000 | 83,333 | 0,000 | 7 | prouvée | 7,181 | 2,413 |
