"""Analyseur de complexité de fichiers Python et C.

Version 2 : le code n'est plus lu comme du simple texte.
- Python : analyse de l'arbre syntaxique avec le module ast.
- C : commentaires et chaînes retirés, puis découpage du code en fonctions.

Utilisation : python src/analyseur_complexite.py fichier1.py fichier2.c
"""
import argparse
import ast
import re
import sys
from dataclasses import dataclass
from pathlib import Path

SEUIL_COMPLEXITE = 10
SEUIL_PROFONDEUR = 4
SEUIL_LIGNES = 50


@dataclass
class Fonction:
    nom: str
    ligne: int
    lignes_code: int
    complexite: int
    profondeur: int


@dataclass
class Rapport:
    fichier: str
    lignes_code: int
    fonctions: list

    @property
    def complexite_max(self):
        return max((f.complexite for f in self.fonctions), default=1)

    @property
    def profondeur_max(self):
        return max((f.profondeur for f in self.fonctions), default=0)


# ---------- Python ----------

BLOCS_PY = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith, ast.Try, ast.Match)
FONCTIONS_PY = (ast.FunctionDef, ast.AsyncFunctionDef)


def _noeuds_fonction(racine):
    """Parcourt une fonction sans entrer dans les fonctions qu'elle définit."""
    a_voir = list(ast.iter_child_nodes(racine))
    while a_voir:
        noeud = a_voir.pop()
        yield noeud
        if not isinstance(noeud, FONCTIONS_PY + (ast.Lambda,)):
            a_voir.extend(ast.iter_child_nodes(noeud))


def _complexite_py(racine):
    total = 1
    for n in _noeuds_fonction(racine):
        if isinstance(n, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.IfExp, ast.ExceptHandler, ast.comprehension)):
            total += 1
            if isinstance(n, ast.comprehension):
                total += len(n.ifs)
        elif isinstance(n, ast.BoolOp):
            total += len(n.values) - 1
        elif isinstance(n, ast.match_case):
            total += 1
    return total


def _profondeur_py(noeud, niveau=0):
    maximum = niveau
    for enfant in ast.iter_child_nodes(noeud):
        if isinstance(enfant, FONCTIONS_PY):
            continue
        # Un elif est un If dans l'orelse d'un If : il reste au même niveau
        elif_ = isinstance(noeud, ast.If) and isinstance(enfant, ast.If) and enfant in noeud.orelse
        suivant = niveau + (1 if isinstance(enfant, BLOCS_PY) and not elif_ else 0)
        maximum = max(maximum, _profondeur_py(enfant, suivant))
    return maximum


def _lignes_py(source):
    """Lignes de code hors lignes vides, commentaires et docstrings."""
    arbre = ast.parse(source)
    exclues = set()
    for n in ast.walk(arbre):
        if isinstance(n, FONCTIONS_PY + (ast.ClassDef, ast.Module)) and n.body:
            premier = n.body[0]
            if isinstance(premier, ast.Expr) and isinstance(premier.value, ast.Constant) and isinstance(premier.value.value, str):
                exclues.update(range(premier.lineno, premier.end_lineno + 1))
    return sum(1 for i, l in enumerate(source.splitlines(), 1)
               if i not in exclues and l.strip() and not l.strip().startswith("#"))


def analyser_python(source, nom="<python>"):
    arbre = ast.parse(source)
    fonctions = []
    for n in ast.walk(arbre):
        if isinstance(n, FONCTIONS_PY):
            texte = "\n".join(source.splitlines()[n.lineno - 1:n.end_lineno])
            fonctions.append(Fonction(n.name, n.lineno, _lignes_py_bloc(texte), _complexite_py(n), _profondeur_py(n)))
    # Le code écrit hors de toute fonction compte aussi, comme dans un script
    complexite_module = _complexite_py(arbre)
    if complexite_module > 1:
        fonctions.append(Fonction("<module>", 1, _lignes_py(source), complexite_module, _profondeur_py(arbre)))
    return Rapport(nom, _lignes_py(source), sorted(fonctions, key=lambda f: f.ligne))


def _lignes_py_bloc(texte):
    return sum(1 for l in texte.splitlines() if l.strip() and not l.strip().startswith("#"))


# ---------- C ----------

def nettoyer_c(source):
    """Remplace commentaires et chaînes par des espaces, en gardant les sauts de ligne."""
    sortie, i, n = [], 0, len(source)
    while i < n:
        c = source[i]
        if source.startswith("//", i):
            while i < n and source[i] != "\n":
                i += 1
        elif source.startswith("/*", i):
            fin = source.find("*/", i + 2)
            fin = n if fin == -1 else fin + 2
            sortie.append("\n" * source.count("\n", i, fin))
            i = fin
        elif c in "\"'":
            sortie.append(" ")
            i += 1
            while i < n and source[i] != c and source[i] != "\n":
                i += 2 if source[i] == "\\" else 1
            i += 1
        else:
            sortie.append(c)
            i += 1
    return "".join(sortie)


MOTS_DECISION_C = re.compile(r"\b(if|for|while|case)\b|&&|\|\||\?")
MOTS_BLOC_C = re.compile(r"\b(if|else|for|while|do|switch)\b[^;{}]*$")
ENTETE_C = re.compile(r"([A-Za-z_]\w*)\s*\([^;{}]*\)\s*$")


def _sans_parentheses(texte):
    """Retire le contenu des parenthèses : les ; d'un for ne doivent pas couper l'instruction."""
    precedent = None
    while precedent != texte:
        precedent, texte = texte, re.sub(r"\([^()]*\)", "", texte)
    return texte


def _profondeur_c(corps):
    """Profondeur des blocs de contrôle ; un else if reste au même niveau."""
    pile, maximum, debut = [], 0, 0
    for m in re.finditer(r"[{}]", corps):
        if m.group() == "{":
            avant = _sans_parentheses(corps[debut:m.start()])
            controle = bool(MOTS_BLOC_C.search(avant))
            sinon_si = bool(re.search(r"\belse\s+if\b[^;{}]*$", avant)) or bool(re.search(r"\belse\s*$", avant))
            pile.append(controle and not sinon_si)
            maximum = max(maximum, sum(pile))
        elif pile:
            pile.pop()
        debut = m.end()
    return maximum


def analyser_c(source, nom="<c>"):
    propre = nettoyer_c(source)
    lignes = sum(1 for l in propre.splitlines() if l.strip())
    fonctions, niveau, debut_bloc, fin_prec = [], 0, 0, 0
    for m in re.finditer(r"[{};]", propre):
        s = m.group()
        if s == "{":
            if niveau == 0:
                debut_bloc = m.start()
                entete = ENTETE_C.search(propre[fin_prec:m.start()])
                nom_f = entete.group(1) if entete else None
            niveau += 1
        elif s == "}":
            niveau -= 1
            if niveau == 0:
                if nom_f and nom_f not in ("if", "for", "while", "switch"):
                    corps = propre[debut_bloc + 1:m.start()]
                    complexite = 1 + len(MOTS_DECISION_C.findall(corps))
                    n_lignes = sum(1 for l in propre[debut_bloc:m.end()].splitlines() if l.strip()) + 1
                    fonctions.append(Fonction(nom_f, propre.count("\n", 0, debut_bloc) + 1, n_lignes,
                                              complexite, _profondeur_c(corps)))
                fin_prec = m.end()
        elif niveau == 0:
            fin_prec = m.end()
    return Rapport(nom, lignes, fonctions)


# ---------- Rapport ----------

def analyser_fichier(chemin):
    chemin = Path(chemin)
    source = chemin.read_text(encoding="utf-8", errors="replace")
    if chemin.suffix == ".py":
        return analyser_python(source, str(chemin))
    if chemin.suffix in (".c", ".h"):
        return analyser_c(source, str(chemin))
    raise ValueError(f"Format non pris en charge : {chemin.suffix}")


def suggestions(rapport):
    """Des conseils tirés des mesures, pour chaque fonction qui dépasse un seuil."""
    conseils = []
    for f in rapport.fonctions:
        if f.complexite > SEUIL_COMPLEXITE:
            conseils.append(f"{f.nom} (ligne {f.ligne}) : complexité {f.complexite}, à découper en fonctions plus petites.")
        if f.profondeur > SEUIL_PROFONDEUR:
            conseils.append(f"{f.nom} (ligne {f.ligne}) : {f.profondeur} niveaux d'imbrication, à aplatir.")
        if f.lignes_code > SEUIL_LIGNES:
            conseils.append(f"{f.nom} (ligne {f.ligne}) : {f.lignes_code} lignes, fonction longue.")
    return conseils


def texte_rapport(r):
    lignes = [f"Fichier : {r.fichier}", f"Lignes de code : {r.lignes_code}", f"Fonctions : {len(r.fonctions)}",
              f"Complexité maximale : {r.complexite_max}", f"Profondeur maximale : {r.profondeur_max}", ""]
    for f in sorted(r.fonctions, key=lambda x: -x.complexite):
        lignes.append(f"  {f.nom:<30} complexité {f.complexite:>3}  profondeur {f.profondeur:>2}  lignes {f.lignes_code:>4}")
    conseils = suggestions(r)
    lignes += ["", "Suggestions :"] + ([f"  - {c}" for c in conseils] or ["  Aucune fonction ne dépasse les seuils."])
    return "\n".join(lignes)


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Mesure la complexité de fichiers Python et C.")
    parser.add_argument("fichiers", nargs="+")
    args = parser.parse_args(arguments)
    code = 0
    for chemin in args.fichiers:
        try:
            print(texte_rapport(analyser_fichier(chemin)), "\n")
        except (OSError, ValueError, SyntaxError) as erreur:
            print(f"{chemin} : {erreur}", file=sys.stderr)
            code = 1
    return code


if __name__ == "__main__":
    sys.exit(main())
