# src/extract.py
# RÔLE : Lire le fichier CSV brut et retourner un DataFrame Pandas
# C'est la phase "E" du ETL — on touche pas encore aux données

import pandas as pd
import os

def extract(filepath: str) -> pd.DataFrame:
    """
    Lit le fichier CSV source et retourne un DataFrame brut.
    
    Args:
        filepath: chemin vers le fichier CSV
    
    Returns:
        DataFrame Pandas avec les données brutes
    """
    
    # Vérification que le fichier existe
    if not os.path.exists(filepath):
        raise FileNotFoundError(f" Fichier introuvable : {filepath}")
    
    print(f"Extraction depuis : {filepath}")
    
    # encoding='latin1' car le fichier contient des caractères spéciaux européens
    # sans ça, Python crash sur les accents
    df = pd.read_csv(filepath, encoding='latin1')
    
    print(f" Extraction réussie : {len(df):,} lignes, {len(df.columns)} colonnes")
    print(f" Colonnes : {list(df.columns)}")
    
    return df