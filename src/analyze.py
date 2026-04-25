# src/analyze.py
# RÔLE : Exécuter des requêtes analytiques SQL sur la base chargée
# C'est la partie qui impressionne les recruteurs data

import sqlite3
import pandas as pd

def run_analyses(db_path: str) -> None:
    """
    Exécute et affiche les résultats de requêtes analytiques SQL.
    
    Args:
        db_path: chemin vers la base SQLite
    """
    
    conn = sqlite3.connect(db_path)
    
    print("\n" + "="*60)
    print(" ANALYSES SQL — E-COMMERCE PIPELINE")
    print("="*60)
    
    # ─────────────────────────────────────────────
    # ANALYSE 1 — Chiffre d'affaires mensuel
    # Agrégation simple + GROUP BY + ORDER BY
    # ─────────────────────────────────────────────
    query_1 = """
        SELECT 
            Year,
            Month,
            ROUND(SUM(TotalAmount), 2)      AS revenue,
            COUNT(DISTINCT InvoiceNo)        AS nb_orders,
            COUNT(DISTINCT CustomerID)       AS nb_customers,
            ROUND(AVG(TotalAmount), 2)       AS avg_order_value
        FROM orders
        GROUP BY Year, Month
        ORDER BY Year, Month
    """
    df1 = pd.read_sql_query(query_1, conn)
    print("\n 1. Chiffre d'affaires mensuel :")
    print(df1.to_string(index=False))
    
    # ─────────────────────────────────────────────
    # ANALYSE 2 — Top 10 clients par CA
    # JOIN entre deux tables + agrégation
    # ─────────────────────────────────────────────
    query_2 = """
        SELECT 
            o.CustomerID,
            c.Country,
            ROUND(SUM(o.TotalAmount), 2)    AS total_spent,
            COUNT(DISTINCT o.InvoiceNo)      AS nb_orders,
            ROUND(AVG(o.TotalAmount), 2)     AS avg_basket
        FROM orders o
        JOIN customers c ON o.CustomerID = c.CustomerID
        GROUP BY o.CustomerID, c.Country
        ORDER BY total_spent DESC
        LIMIT 10
    """
    df2 = pd.read_sql_query(query_2, conn)
    print("\n 2. Top 10 clients par chiffre d'affaires :")
    print(df2.to_string(index=False))
    
    # ─────────────────────────────────────────────
    # ANALYSE 3 — Top 10 produits par revenus
    # JOIN 3 tables
    # ─────────────────────────────────────────────
    query_3 = """
        SELECT 
            p.StockCode,
            p.Description,
            SUM(o.Quantity)                  AS total_qty,
            ROUND(SUM(o.TotalAmount), 2)     AS total_revenue,
            COUNT(DISTINCT o.InvoiceNo)      AS nb_orders
        FROM orders o
        JOIN products p ON o.StockCode = p.StockCode
        GROUP BY p.StockCode, p.Description
        ORDER BY total_revenue DESC
        LIMIT 10
    """
    df3 = pd.read_sql_query(query_3, conn)
    print("\n 3. Top 10 produits par revenus :")
    print(df3.to_string(index=False))
    
    # ─────────────────────────────────────────────
    # ANALYSE 4 — CA par pays (avec % du total)
    # Subquery + calcul de pourcentage
    # ─────────────────────────────────────────────
    query_4 = """
        SELECT 
            c.Country,
            ROUND(SUM(o.TotalAmount), 2)     AS revenue,
            COUNT(DISTINCT o.CustomerID)     AS nb_customers,
            ROUND(
                SUM(o.TotalAmount) * 100.0 / 
                (SELECT SUM(TotalAmount) FROM orders), 
            2)                               AS pct_revenue
        FROM orders o
        JOIN customers c ON o.CustomerID = c.CustomerID
        GROUP BY c.Country
        ORDER BY revenue DESC
        LIMIT 10
    """
    df4 = pd.read_sql_query(query_4, conn)
    print("\n 4. Chiffre d'affaires par pays (Top 10) :")
    print(df4.to_string(index=False))
    
    # ─────────────────────────────────────────────
    # ANALYSE 5 — Fonctions de fenêtrage (WINDOW FUNCTIONS)
    # C'est le niveau avancé qui différencie les profils
    # ROW_NUMBER, RANK, LAG, running total
    # ─────────────────────────────────────────────
    query_5 = """
        WITH monthly_revenue AS (
            SELECT 
                Year,
                Month,
                ROUND(SUM(TotalAmount), 2) AS revenue
            FROM orders
            GROUP BY Year, Month
        )
        SELECT 
            Year,
            Month,
            revenue,
            -- Rang du mois par CA (1 = meilleur mois)
            RANK() OVER (ORDER BY revenue DESC)          AS revenue_rank,
            -- CA du mois précédent (LAG)
            LAG(revenue, 1) OVER (ORDER BY Year, Month)  AS prev_month_revenue,
            -- Croissance mensuelle en %
            ROUND(
                (revenue - LAG(revenue, 1) OVER (ORDER BY Year, Month)) * 100.0 /
                LAG(revenue, 1) OVER (ORDER BY Year, Month),
            2)                                           AS growth_pct,
            -- Cumul du CA (running total)
            ROUND(SUM(revenue) OVER (ORDER BY Year, Month), 2) AS cumulative_revenue
        FROM monthly_revenue
        ORDER BY Year, Month
    """
    df5 = pd.read_sql_query(query_5, conn)
    print("\n 5. Analyse temporelle avec window functions :")
    print(df5.to_string(index=False))
    
    # ─────────────────────────────────────────────
    # ANALYSE 6 — Segmentation RFM simplifiée
    # Recency / Frequency / Monetary
    # C'est LA technique marketing data par excellence
    # ─────────────────────────────────────────────
    query_6 = """
        SELECT 
            CustomerID,
            -- Recency : nb de jours depuis dernière commande
            CAST(
                (julianday('2011-12-31') - julianday(MAX(InvoiceDate)))
            AS INTEGER)                      AS recency_days,
            -- Frequency : nb de commandes distinctes
            COUNT(DISTINCT InvoiceNo)        AS frequency,
            -- Monetary : CA total généré
            ROUND(SUM(TotalAmount), 2)       AS monetary
        FROM orders
        GROUP BY CustomerID
        ORDER BY monetary DESC
        LIMIT 20
    """
    df6 = pd.read_sql_query(query_6, conn)
    print("\n 6. Segmentation RFM clients (Top 20) :")
    print(df6.to_string(index=False))
    
    conn.close()
    print("\n Toutes les analyses terminées.")