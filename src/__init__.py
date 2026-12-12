"""
Jelajah Tourism Experience Analytics
====================================
Reusable package that powers every deliverable in this project:

    config         -> paths, brand palette and lookup constants (single source of truth)
    data_loader    -> reads the raw Excel files
    preprocessing  -> cleaning, validation and feature engineering
    database       -> builds / queries the SQLite warehouse used by SQL + Streamlit
    analytics      -> reusable KPI and aggregation functions
    ml_models      -> rating regression + visit-mode classification
    recommender    -> collaborative + content-based attraction recommender
"""
__version__ = "1.0.0"
