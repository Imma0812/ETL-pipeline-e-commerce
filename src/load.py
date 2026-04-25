# src/load.py
# RÔLE : Charger les tables transformées dans une base SQLite
# C'est la phase "L" du ETL

import sqlite3
import pandas as pd
import os

def load(tables: dict, db_path: str) -> None:
    """
    Charge les DataFrames dans une base de données SQLite.
    
    Args:
        tables: dictionnaire {nom_table: DataFrame}
        db_path: chemin vers le fichier .db SQLite
    """
    
    print(f"\n Chargement dans SQLite : {db_path}")
    
    # Créer le dossier database/ s'il n'existe pas
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    # Connexion à la base SQLite
    # Si le fichier .db n'existe pas, SQLite le crée automatiquement
    conn = sqlite3.connect(db_path)
    
    try:
        for table_name, df in tables.items():
            
            # if_exists='replace' → recrée la table à chaque run
            # (utile pour le développement — en prod on utiliserait 'append')
            # index=False → on n'écrit pas l'index Pandas comme colonne SQL
            df.to_sql(
                name=table_name,
                con=conn,
                if_exists='replace',
                index=False
            )
            
            print(f"    Table '{table_name}' chargée : {len(df):,} lignes")
        
        # Valider toutes les écritures
        conn.commit()
        print(f"\n Base de données créée avec succès : {db_path}")
        
    except Exception as e:
        # En cas d'erreur, annuler toutes les écritures
        conn.rollback()
        raise Exception(f" Erreur lors du chargement : {e}")
    
    finally:
        # Toujours fermer la connexion, même en cas d'erreur
        conn.close()