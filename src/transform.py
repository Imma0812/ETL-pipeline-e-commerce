# src/transform.py
# RÔLE : Nettoyer, valider et enrichir les données brutes
# C'est la phase "T" du ETL, en gros le vrai travail analytique

import pandas as pd

def transform(df: pd.DataFrame) -> dict:
    """
    Nettoie et transforme le DataFrame brut en plusieurs tables relationnelles.
    
    Args:
        df: DataFrame brut issu de l'extraction
    
    Returns:
        Dictionnaire contenant les tables nettoyées :
        {
            'orders': table des commandes,
            'customers': table des clients,
            'products': table des produits
        }
    """
    
    print("\n Début de la transformation...")
    print(f"   Lignes initiales : {len(df):,}")
    
    # ─────────────────────────────────────────────
    # 1. NETTOYAGE GÉNÉRAL
    # ─────────────────────────────────────────────
    
    # Supprimer les doublons exacts
    df = df.drop_duplicates()
    print(f"   Après suppression doublons : {len(df):,} lignes")
    
    # Supprimer les lignes sans CustomerID
    # (on ne peut pas analyser les clients sans ID)
    df = df.dropna(subset=['CustomerID'])
    print(f"   Après suppression CustomerID nuls : {len(df):,} lignes")
    
    # Supprimer les lignes avec Description nulle
    df = df.dropna(subset=['Description'])
    
    # Supprimer les transactions annulées
    # (les annulations ont un InvoiceNo commençant par 'C')
    df = df[~df['InvoiceNo'].astype(str).str.startswith('C')]
    print(f"   Après suppression annulations : {len(df):,} lignes")
    
    # Supprimer les quantités négatives ou nulles
    df = df[df['Quantity'] > 0]
    
    # Supprimer les prix négatifs ou nuls
    df = df[df['UnitPrice'] > 0]
    print(f"   Après nettoyage quantités/prix : {len(df):,} lignes")
    
    # ─────────────────────────────────────────────
    # 2. TYPAGE DES COLONNES
    # ─────────────────────────────────────────────
    
    # Convertir InvoiceDate en datetime
    # format='%m/%d/%Y %H:%M' = format exact du fichier
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'], format='%m/%d/%Y %H:%M')
    
    # CustomerID en entier (il était en float à cause des NaN)
    df['CustomerID'] = df['CustomerID'].astype(int)
    
    # Nettoyer les espaces dans Description
    df['Description'] = df['Description'].str.strip().str.upper()
    
    # ─────────────────────────────────────────────
    # 3. ENRICHISSEMENT — nouvelles colonnes calculées
    # ─────────────────────────────────────────────
    
    # Montant total par ligne = quantité × prix unitaire
    df['TotalAmount'] = df['Quantity'] * df['UnitPrice']
    
    # Extraire des dimensions temporelles pour l'analyse
    df['Year']    = df['InvoiceDate'].dt.year
    df['Month']   = df['InvoiceDate'].dt.month
    df['Day']     = df['InvoiceDate'].dt.day
    df['DayOfWeek'] = df['InvoiceDate'].dt.day_name()  # ex: "Monday"
    df['Hour']    = df['InvoiceDate'].dt.hour
    
    # ─────────────────────────────────────────────
    # 4. CONSTRUCTION DES TABLES RELATIONNELLES
    # ─────────────────────────────────────────────
    # On sépare les données en 3 tables distinctes
    # comme dans un vrai Data Warehouse (modèle en étoile simplifié)
    
    # TABLE ORDERS — une ligne = une ligne de commande
    orders = df[[
        'InvoiceNo', 'CustomerID', 'StockCode',
        'Quantity', 'UnitPrice', 'TotalAmount',
        'InvoiceDate', 'Year', 'Month', 'Day', 'DayOfWeek', 'Hour'
    ]].copy()
    
    # TABLE CUSTOMERS — une ligne = un client unique
    customers = df[['CustomerID', 'Country']]\
        .drop_duplicates(subset=['CustomerID'])\
        .copy()
    
    # TABLE PRODUCTS — une ligne = un produit unique
    products = df[['StockCode', 'Description', 'UnitPrice']]\
        .drop_duplicates(subset=['StockCode'])\
        .sort_values('StockCode')\
        .copy()
    
    print(f"\n Transformation terminée :")
    print(f"    orders    : {len(orders):,} lignes")
    print(f"    customers : {len(customers):,} lignes")
    print(f"    products  : {len(products):,} lignes")
    
    return {
        'orders': orders,
        'customers': customers,
        'products': products
    }