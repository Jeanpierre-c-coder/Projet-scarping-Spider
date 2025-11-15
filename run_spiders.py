#!/usr/bin/env python3
import os
import sys
import subprocess
from datetime import datetime

#  Chemin absolu de ton projet Scrapy
PROJECT_PATH = r"C:\Users\konde.JEAN\Downloads\projet_scrapy"

def setup_environment():
    # Ajoute au sys.path du processus courant (utile si on exécute des imports locaux)
    if PROJECT_PATH not in sys.path:
        sys.path.insert(0, PROJECT_PATH)
    # Place le CWD sur la racine du projet (là où se trouve scrapy.cfg)
    os.chdir(PROJECT_PATH)
    os.makedirs('logs', exist_ok=True)
    os.makedirs('data/exports', exist_ok=True)
    print(f"[INFO] Répertoire de travail : {PROJECT_PATH}")

    # Sanity-check
    assert os.path.isfile(os.path.join(PROJECT_PATH, "scrapy.cfg")), \
        "scrapy.cfg introuvable à la racine du projet"
    assert os.path.isdir(os.path.join(PROJECT_PATH, "projet_scrapy")), \
        "Dossier 'projet_scrapy' introuvable"
    assert os.path.isfile(os.path.join(PROJECT_PATH, "projet_scrapy", "__init__.py")), \
        "projet_scrapy/__init__.py manquant"
    assert os.path.isdir(os.path.join(PROJECT_PATH, "projet_scrapy", "spiders")), \
        "Dossier 'projet_scrapy/spiders' introuvable"
    assert os.path.isfile(os.path.join(PROJECT_PATH, "projet_scrapy", "spiders", "__init__.py")), \
        "projet_scrapy/spiders/__init__.py manquant"

def run_spider(spider_name: str):
    print(f"▶ Démarrage du spider : {spider_name}")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = f"logs/{spider_name}_{timestamp}.log"

    # IMPORTANT : on propage un PYTHONPATH explicite au sous-processus
    env = os.environ.copy()
    env["PYTHONPATH"] = PROJECT_PATH + os.pathsep + env.get("PYTHONPATH", "")

    # Utilise la même instance Python que ce script (évite les collisions d’environnements conda)
    command = [
        sys.executable, "-m", "scrapy", "crawl", spider_name,
        "-s", f"LOG_FILE={log_file}",
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            cwd=PROJECT_PATH,
            env=env,             # <<<<<< clé pour éviter ModuleNotFoundError
            check=False
        )
        if result.returncode == 0:
            print(f" {spider_name} terminé avec succès !")
            if result.stdout:
                print(result.stdout[-400:])
        else:
            print(f" {spider_name} a échoué.")
            if result.stderr:
                print(result.stderr)

    except Exception as e:
        print(f" Erreur d'exécution pour {spider_name}: {e}")

def main():
    setup_environment()
    
    print("         PROJET SCRAPY - LANCEMENT DES SPIDERS         ")
   
    for s in ["quotes_premium", "authors", "advanced_quotes"]:
        run_spider(s)
        

if __name__ == "__main__":
    main()
