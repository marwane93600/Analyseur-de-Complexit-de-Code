# Analyseur de Complexité de Code

> Projet Python, analyse statique | Première version en groupe en L1 CMI, Université Paris Nanterre, reprise en 2026

Mesure trois choses, fonction par fonction, dans des fichiers Python et C : les lignes de code, la complexité cyclomatique et la profondeur d'imbrication. L'outil signale ensuite les fonctions qui dépassent un seuil.

## Ce que la version 2 corrige

La première version cherchait des mots dans le texte. Elle comptait donc aussi les « if » des commentaires et ceux inclus dans d'autres mots, et ne voyait aucune imbrication en Python.

- **Python :** analyse de l'arbre syntaxique avec le module `ast`.
- **C :** retrait des commentaires et des chaînes, puis découpage du code en fonctions.
- **Suggestions :** elles nomment la fonction et la ligne à revoir, au lieu d'un conseil identique pour tous les fichiers.

## Utilisation

```bash
python src/analyseur_complexite.py mon_programme.c mon_script.py
```

## Tests

```bash
pip install pytest
pytest tests/
```

## Limites

En C, le préprocesseur n'est pas exécuté, donc les macros ne sont pas analysées. Un bloc sans accolades ne compte pas dans la profondeur.

## Structure

```
src/analyseur_complexite.py   # Le programme
tests/test_analyseur.py       # Les tests
report/Rapport.pdf            # Le rapport de la première version
```

## Auteurs

Première version : Marwane El Bachir, Lucas Moreira Dos Santos, Jade Khattab.
Version 2 : Marwane El Bachir, avec l'aide d'une IA pour le code.
