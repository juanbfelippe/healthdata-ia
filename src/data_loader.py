from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1] / "data"

def load_data():
    atendimentos = pd.read_csv(BASE_DIR / "atendimentos.csv")
    faturamento = pd.read_csv(BASE_DIR / "faturamento.csv")
    indicadores = pd.read_csv(BASE_DIR / "indicadores.csv")
    return atendimentos, faturamento, indicadores
