# L'énergie est estimée, jamais présentée comme mesurée

Le banc d'essai mesure directement le temps CPU, le pic mémoire et le nombre d'E/S et d'appels réseau. L'énergie, elle, est déduite de ces mesures par une méthode documentée dans `docs/`, et elle est toujours étiquetée « énergie estimée ». Les compteurs matériels comme RAPL ne sont ni disponibles ni comparables sur les machines du jury. Une estimation honnête et reproductible vaut mieux qu'un chiffre en joules impossible à vérifier, que le jury d'un défi d'éco-conception pourrait contester.
