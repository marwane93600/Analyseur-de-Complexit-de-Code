# Analyseur de Complexité de Code

> Projet Python — Analyse statique | L3 CMI Data Science, Université Paris Nanterre

Outil d'**analyse statique de code source** en Python. Il calcule automatiquement trois métriques de qualité logicielle sur n'importe quel fichier C ou Python.

## Métriques calculées

| Métrique | Description |
|----------|-------------|
| **Complexité cyclomatique** | Nombre de chemins d'exécution indépendants (branches `if`, `while`, `for`…) |
| **Profondeur de nidification** | Niveau maximal d'imbrication des blocs `{}` |
| **Lignes de code effectives** | Lignes hors commentaires et lignes vides |

## Structure

```
analyseur-complexite/
├── src/
│   └── analyseur_complexite.py   # Script principal
├── report/
│   └── Rapport.pdf               # Rapport du projet
└── README.md
```

## Utilisation

```bash
python src/analyseur_complexite.py
```

Le script génère automatiquement un rapport `rapport_detaille_<fichier>.txt` pour chaque fichier analysé.

## Exemple de sortie

```
Rapport d'analyse du fichier : mon_programme.c
Nombre de lignes de code : 142
Complexité cyclomatique  : 18
Profondeur de nidification : 4
```

## Stack technique

| Outil | Usage |
|-------|-------|
| Python 3 | Langage principal |
| `re` | Parsing du code source par expressions régulières |
| `os` | Gestion des fichiers |

## Auteur

**Marwane El Bachir** — [LinkedIn](https://www.linkedin.com/in/marwane-el-bachir-400b8a389/)  
L3 CMI Data Science — Université Paris Nanterre
