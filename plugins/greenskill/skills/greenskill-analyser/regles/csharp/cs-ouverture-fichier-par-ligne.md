---
id: cs-ouverture-fichier-par-ligne
langage: csharp
ressource: es
statut: non-prouvée
sources:
  - https://learn.microsoft.com/en-us/dotnet/api/system.io.file.appendalltext
  - https://learn.microsoft.com/en-us/dotnet/api/system.io.file.appendtext
---

# Réouverture d’un fichier pour chaque ligne

## Reconnaître

Dans une boucle d’export, suivre le chemin transmis à `File.AppendAllText`.
La règle concerne une série de petites écritures vers le même fichier.
Vérifier qui d’autre lit, remplace ou écrit ce fichier pendant l’export.

## Pourquoi ça coûte

Chaque appel ouvre le fichier, écrit puis le ferme. Un flux conservé pendant
l’export peut regrouper plusieurs petites écritures dans un tampon et réutiliser
le descripteur. Le nombre d’appels système diminue pour un contenu final identique.

## Corriger

```csharp
// Avant
foreach (string row in rows)
    File.AppendAllText(path, row + "\n");

// Après, pour une liste dont on connaît la taille
if (rows.Count > 0)
{
    using var writer = File.AppendText(path);
    foreach (string row in rows)
    {
        writer.Write(row);
        writer.Write('\n');
    }
}
```

Conserver le mode ajout, l’encodage et le séparateur. Fermer le flux avant
de relire le fichier. Sur une entrée vide, l’original ne crée aucun fichier.
Le test sur `Count` préserve ce comportement sans parcourir la liste.

## Quand ne pas corriger

Si un lecteur doit voir chaque ligne immédiatement, le tampon change le délai de visibilité.
La fermeture entre les lignes peut aussi servir à la rotation du journal ou au partage
avec un autre rédacteur. Vérifier ces contraintes avant de prolonger l’ouverture.

Conserver l’écriture par ligne si la reprise après erreur exige de retrouver
toutes les lignes précédant l’échec. Un substitut UTF-16 isolé peut faire échouer
l’encodage du tampon à la fermeture alors qu’il contient encore des lignes valides.
