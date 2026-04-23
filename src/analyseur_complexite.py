import re
import os

# Fonction pour compter les lignes de code dans un fichier
def count_lines_of_code(file_path):
    with open(file_path, 'r') as file:
        lines = file.readlines()
        # Filtrer les lignes vides et les commentaires
        code_lines = [line.strip() for line in lines if not re.match(r'^\s*(#|$)', line)]
        return len(code_lines)

# Fonction pour calculer la complexité cyclomatique
def calculate_cyclomatic_complexity(file_path):
    with open(file_path, 'r') as file:
        code = file.read()
        # Nombre d'instructions de décision (if, switch, while, for, etc.)
        decision_count = code.count("if") + code.count("else") + code.count("case") + code.count("while") + code.count("for")
        # Nombre total de branches = nombre d'instructions de décision + 1
        return decision_count + 1

# Fonction pour calculer la profondeur de nidification
def calculate_nesting_depth(file_path):
    with open(file_path, 'r') as file:
        lines = file.readlines()
        max_depth = 0
        current_depth = 0
        for line in lines:
            # Compter les ouvertures et les fermetures de blocs
            current_depth += line.count("{") - line.count("}")
            max_depth = max(max_depth, current_depth)
        return max_depth

# Fonction pour générer un rapport d'analyse
def generate_report(file_paths):
    for file_path in file_paths:
        if not os.path.exists(file_path):
            print("Le fichier {} n'existe pas.".format(file_path))
            continue

        lines_of_code = count_lines_of_code(file_path)
        cyclomatic_complexity = calculate_cyclomatic_complexity(file_path)
        nesting_depth = calculate_nesting_depth(file_path)

        print("Rapport d'analyse du fichier :", file_path)
        print("Nombre de lignes de code :", lines_of_code)
        print("Complexité cyclomatique :", cyclomatic_complexity)
        print("Profondeur de nidification :", nesting_depth)

        # Générer un rapport détaillé
        with open("rapport_detaille_{}.txt".format(os.path.basename(file_path)), "w") as report_file:
            report_file.write("Rapport d'analyse du fichier : {}\n".format(file_path))
            report_file.write("Nombre de lignes de code : {}\n".format(lines_of_code))
            report_file.write("Complexité cyclomatique : {}\n".format(cyclomatic_complexity))
            report_file.write("Profondeur de nidification : {}\n".format(nesting_depth))

# Fonction pour suggérer des améliorations
def suggest_improvements(file_paths):
    for file_path in file_paths:
        if not os.path.exists(file_path):
            print("Le fichier {} n'existe pas.".format(file_path))
            continue

        with open("ameliorations_{}.txt".format(os.path.basename(file_path)), "w") as improvement_file:
            improvement_file.write("Suggestions d'améliorations pour le fichier : {}\n".format(file_path))
            improvement_file.write("- Simplifier les structures de contrôle pour réduire la complexité cyclomatique.\n")
            improvement_file.write("- Diviser le code en fonctions pour améliorer la lisibilité et la maintenabilité.\n")
            improvement_file.write("- Éviter les structures de contrôle trop profondément imbriquées.\n")
            improvement_file.write("- Utiliser des noms de variables et de fonctions explicites pour faciliter la compréhension du code.\n")

# Exemple d'utilisation
file_paths = ["fichier1.c", "fichier2.c", "fichier3.c"]  # Remplacez les noms des fichiers par les chemins d'accès de vos fichiers C
generate_report(file_paths)
suggest_improvements(file_paths)
