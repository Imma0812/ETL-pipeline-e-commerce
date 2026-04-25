# main.py
# RÔLE : Orchestrer tout le pipeline ETL de bout en bout
# Un seul fichier à lancer pour tout exécuter

from src.extract import extract
from src.transform import transform
from src.load import load
from src.analyze import run_analyses

# ── Chemins ──────────────────────────────────────
RAW_DATA_PATH = "data/raw/data.csv"
DB_PATH       = "database/ecommerce.db"

def main():
    print(" Démarrage du pipeline ETL E-Commerce\n")
    print("="*50)
    
    # EXTRACT
    df_raw = extract(RAW_DATA_PATH)
    
    # TRANSFORM
    tables = transform(df_raw)
    
    # LOAD
    load(tables, DB_PATH)
    
    # ANALYZE
    run_analyses(DB_PATH)
    
    print("\n" + "="*50)
    print(" Pipeline ETL terminé avec succès !")

if __name__ == "__main__":
    main()