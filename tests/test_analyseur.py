import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from analyseur_complexite import analyser_c, analyser_python, nettoyer_c, suggestions

CHERCHER = """int chercher(int t[], int n, int x) {
  for (int i = 0; i < n; i++) {
    if (t[i] == x) {
      return i;
    }
  }
  return -1;
}
"""


def test_exemple_c():
    r = analyser_c(CHERCHER)
    f = r.fonctions[0]
    assert (r.lignes_code, f.nom, f.complexite, f.profondeur) == (8, "chercher", 3, 2)


def test_c_ignore_commentaires_et_chaines():
    code = """int f(void) {
  // if while for
  /* if (a) { { { */
  printf("if for while { {");
  return 0;
}"""
    r = analyser_c(code)
    assert r.fonctions[0].complexite == 1
    assert r.fonctions[0].profondeur == 0
    assert r.lignes_code == 4


def test_c_mots_inclus_dans_un_nom():
    r = analyser_c("int f(void) { int notify = 1; int format = 2; return notify + format; }")
    assert r.fonctions[0].complexite == 1


def test_c_conditions_composees_et_else_if():
    code = """int f(int a, int b) {
  if (a && b) { return 1; }
  else if (a || b) { return 2; }
  else { return a ? 3 : 4; }
}"""
    f = analyser_c(code).fonctions[0]
    assert f.complexite == 6
    assert f.profondeur == 1


def test_c_plusieurs_fonctions():
    r = analyser_c("int a(void) { return 1; }\nstruct s { int x; };\nint b(int y) { if (y) { return 2; } return 3; }\n")
    assert [f.nom for f in r.fonctions] == ["a", "b"]


def test_nettoyage_garde_les_numeros_de_ligne():
    assert nettoyer_c("a\n/* x\ny */\nb").count("\n") == 3


def test_python_profondeur_reelle():
    code = """
def f(x):
    for i in x:
        if i:
            while i:
                i -= 1
    return x
"""
    fonction = analyser_python(code).fonctions[0]
    assert fonction.complexite == 4
    assert fonction.profondeur == 3


def test_python_elif_meme_niveau_et_ignore_le_texte():
    code = '''
def f(a):
    """if for while dans un texte"""
    # if for while
    if a == 1:
        return "if for"
    elif a == 2:
        return 2
    return 3
'''
    r = analyser_python(code)
    assert r.fonctions[0].complexite == 3
    assert r.fonctions[0].profondeur == 1
    assert r.lignes_code == 6


def test_python_fonction_interne_comptee_a_part():
    code = """
def ext(a):
    def int_(b):
        if b:
            return 1
    return int_
"""
    r = {f.nom: f.complexite for f in analyser_python(code).fonctions}
    assert r == {"ext": 1, "int_": 2}


def test_python_script_sans_fonction():
    r = analyser_python("for i in range(3):\n    if i:\n        print(i)\n")
    assert [(f.nom, f.complexite, f.profondeur) for f in r.fonctions] == [("<module>", 3, 2)]


def test_c_for_dans_un_for():
    code = "void f(int n) {\n  for (int i = 0; i < n; i++) {\n    for (int j = 0; j < n; j++) {\n      g(i, j);\n    }\n  }\n}\n"
    assert analyser_c(code).fonctions[0].profondeur == 2


def test_suggestions_ciblent_la_fonction():
    code = "def f(x):\n" + "".join(f"    if x == {i}:\n        return {i}\n" for i in range(12))
    conseils = suggestions(analyser_python(code))
    assert len(conseils) == 1 and conseils[0].startswith("f (ligne 1)")
