import yaml
from pathlib import Path
from dotenv import load_dotenv
from rpa.browser import get_browser_context
from rpa.csv_loader import load_single_quote_from_file
from rpa.siigo_ui import SiigoUI
from rpa.quote_flow import process_single_quote
from rpa.utils import log, ensure_dirs
def main():
    load_dotenv()
    with open("config.yaml","r",encoding="utf-8") as f: cfg=yaml.safe_load(f)
    inbox=Path(cfg["paths"]["inbox"]); ensure_dirs([inbox, Path(cfg["paths"]["user_data_dir"]), Path(cfg["paths"]["downloads"]), Path(cfg["paths"]["logs"])])
    files=list(inbox.glob("*.csv"))+list(inbox.glob("*.xlsx"))
    if len(files)!=1: log("Modo 'single-quote': debe haber exactamente 1 archivo en /inbox."); return
    f=files[0]; log(f"Archivo: {f.name}")
    data=load_single_quote_from_file(f)
    ctx,page=get_browser_context(cfg); ui=SiigoUI(page,cfg)
    try:
        process_single_quote(ui,data); log("Proceso completado (staged + autologin).")
    finally:
        page.close(); ctx.close()
if __name__=="__main__": main()
