# import pandas as pd
# from pathlib import Path
# REQUIRED = ["cliente_nit","producto_codigo","descripcion_override","cantidad","valor_unitario"]
# class SingleQuoteData:
#     def __init__(self, header, items):
#         self.header = header; self.items = items
# def _normalize_numbers(df):
#     for c in ["cantidad","valor_unitario","descuento_pct"]:
#         if c in df.columns:
#             df[c] = (df[c].astype(str).str.replace(".", "", regex=False).str.replace(",", ".", regex=False))
# def load_single_quote_from_file(path):
#     p = Path(path)
#     if p.suffix.lower() == ".csv":
#         df = pd.read_csv(p, dtype=str).fillna("")
#     else:
#         df = pd.read_excel(p, dtype=str).fillna("")
#     missing = [c for c in REQUIRED if c not in df.columns]
#     if missing: raise ValueError(f"Faltan columnas obligatorias: {missing}")
#     _normalize_numbers(df)
#     nits = [u for u in df["cliente_nit"].unique().tolist() if str(u).strip()!=""]
#     if len(nits)!=1: raise ValueError(f"Se requiere un único cliente_nit. Encontrados: {nits}")
#     h = df.iloc[0].to_dict()
#     header = {
#         "cliente_nit": h.get("cliente_nit","").strip(),
#         "contacto": h.get("contacto","").strip(),
#         "responsable": h.get("responsable","").strip(),
#         "fecha": h.get("fecha","").strip(),
#         "moneda": h.get("moneda","").strip() or "COP",
#         "encabezado_html": h.get("encabezado_html",""),
#         "condiciones_html": h.get("condiciones_html",""),
#     }
#     items = []
#     for _, row in df.iterrows():
#         try:
#             cant = float(str(row.get("cantidad","0")).strip() or 0)
#             vu = float(str(row.get("valor_unitario","0")).strip() or 0)
#         except: raise ValueError("cantidad/valor_unitario inválidos (usa punto decimal).")
#         items.append({
#             "producto_codigo": str(row.get("producto_codigo","")).strip(),
#             "descripcion_override": str(row.get("descripcion_override","")).strip(),
#             "cantidad": cant, "valor_unitario": vu,
#             "descuento_pct": float(str(row.get("descuento_pct","0")).strip() or 0) if "descuento_pct" in row else 0.0,
#             "impuesto_cargo": str(row.get("impuesto_cargo","")).strip(),
#             "impuesto_retencion": str(row.get("impuesto_retencion","")).strip(),
#             "observaciones": str(row.get("observaciones","")).strip(),
#         })
#     for it in items:
#         if not it["producto_codigo"] or not it["descripcion_override"]:
#             raise ValueError("Ítem inválido: falta producto_codigo o descripcion_override")
#         if it["cantidad"]<=0: raise ValueError("Ítem inválido: cantidad debe ser > 0")
#         if it["valor_unitario"]<0: raise ValueError("Ítem inválido: valor_unitario no puede ser negativo")
#     return SingleQuoteData(header, items)
import pandas as pd
from io import StringIO
from pathlib import Path

REQUIRED = ["cliente_nit","producto_codigo","descripcion_override","cantidad","valor_unitario"]

class SingleQuoteData:
    def __init__(self, header, items):
        self.header = header; self.items = items

def _normalize_numbers(df):
    for c in ["cantidad","valor_unitario","descuento_pct"]:
        if c in df.columns:
            df[c] = (df[c].astype(str)
                        .str.replace(".", "", regex=False)
                        .str.replace(",", ".", regex=False))

def _read_csv_robust(p):
    # Intenta varios encodings comunes de Excel/Windows
    for enc in ("utf-8", "utf-8-sig", "latin-1", "cp1252"):
        try:
            return pd.read_csv(p, dtype=str, encoding=enc).fillna("")
        except UnicodeDecodeError:
            continue
    # Último recurso: leemos en binario y reemplazamos errores
    with open(p, "rb") as f:
        raw = f.read().decode("latin-1", errors="replace")
    return pd.read_csv(StringIO(raw), dtype=str).fillna("")

def load_single_quote_from_file(path):
    p = Path(path)
    if p.suffix.lower() == ".csv":
        df = _read_csv_robust(p)
        # Si usas ';' como separador, descomenta:
        # df = _read_csv_robust(p).pipe(lambda d: pd.read_csv(p, dtype=str, encoding='utf-8', sep=';')).fillna("")
    else:
        df = pd.read_excel(p, dtype=str).fillna("")

    missing = [c for c in REQUIRED if c not in df.columns]
    if missing: raise ValueError(f"Faltan columnas obligatorias: {missing}")

    _normalize_numbers(df)

    nits = [u for u in df["cliente_nit"].unique().tolist() if str(u).strip()!=""]
    if len(nits)!=1: raise ValueError(f"Se requiere un único cliente_nit. Encontrados: {nits}")

    h = df.iloc[0].to_dict()
    header = {
        "cliente_nit": h.get("cliente_nit","").strip(),
        "contacto": h.get("contacto","").strip(),
        "responsable": h.get("responsable","").strip(),
        "fecha": h.get("fecha","").strip(),
        "moneda": h.get("moneda","").strip() or "COP",
        "encabezado_html": h.get("encabezado_html",""),
        "condiciones_html": h.get("condiciones_html",""),
    }

    items = []
    for _, row in df.iterrows():
        try:
            cant = float(str(row.get("cantidad","0")).strip() or 0)
            vu   = float(str(row.get("valor_unitario","0")).strip() or 0)
        except:
            raise ValueError("cantidad/valor_unitario inválidos (usa punto decimal).")
        items.append({
            "producto_codigo":      str(row.get("producto_codigo","")).strip(),
            "descripcion_override": str(row.get("descripcion_override","")).strip(),
            "cantidad": cant, "valor_unitario": vu,
            "descuento_pct": float(str(row.get("descuento_pct","0")).strip() or 0) if "descuento_pct" in row else 0.0,
            "impuesto_cargo":      str(row.get("impuesto_cargo","")).strip(),
            "impuesto_retencion":  str(row.get("impuesto_retencion","")).strip(),
            "observaciones":       str(row.get("observaciones","")).strip(),
        })

    for it in items:
        if not it["producto_codigo"] or not it["descripcion_override"]:
            raise ValueError("Ítem inválido: falta producto_codigo o descripcion_override")
        if it["cantidad"]<=0: raise ValueError("Ítem inválido: cantidad debe ser > 0")
        if it["valor_unitario"]<0: raise ValueError("Ítem inválido: valor_unitario no puede ser negativo")

    return SingleQuoteData(header, items)
