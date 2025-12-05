# # rpa/quote_flow.py
# # -*- coding: utf-8 -*-

# import time
# from rpa.utils import log, screenshot_on_error


# @screenshot_on_error
# def process_single_quote(ui, data):
#     """
#     Flujo de una sola cotización (staged + autologin).
#     Orquesta el proceso y delega la interacción de UI al SiigoUI.
#     """
#     # 1) Login y navegación
#     ui.login_if_needed()

#     log("---- Abrir Crear→Cotización ----")
#     ui.open_new_quote_via_menu()

#     log("---- Seleccionar Cliente ----")
#     ui.select_client_or_abort(data.header["cliente_nit"])

#     # Parada opcional por configuración
#     if ui.cfg["siigo"]["behavior"].get("stop_after_client_selection", False):
#         log("STOP: Detenido tras seleccionar cliente (config.behavior.stop_after_client_selection=true)")
#         return

#     # 2) Ítems
#     items = data.items
#     if ui.cfg["siigo"]["behavior"].get("only_first_item", False):
#         items = items[:1]

#     log("---- Llenar ítems ----")
#     ui.add_item_rows_exact(items)

#     # Clic fuera de la grilla + espera corta para asentar la fila
#     ui.commit_row_edits()

#     if ui.cfg["siigo"]["behavior"].get("stop_before_save", False):
#         log("STOP: Detenido antes de Guardar (config.behavior.stop_before_save=true)")
#         return

#     # Guardar (simple)
#     save_btn = ui.get_save_button()
#     save_btn.scroll_into_view_if_needed()
#     save_btn.click()

#     # Espera ciega post-guardar (sin verificar toasts/URL)
#     ui.wait_after_save_blind()
#     log("Guardado ejecutado.")



# rpa/quote_flow.py
# -*- coding: utf-8 -*-

import time
from rpa.utils import log, screenshot_on_error


@screenshot_on_error
def process_single_quote(ui, data):
    """
    Flujo de una sola cotización (staged + autologin).
    Orquesta el proceso y delega la interacción de UI al SiigoUI.
    """
    # 1) Login y navegación
    ui.login_if_needed()

    log("---- Abrir Crear→Cotización ----")
    ui.open_new_quote_via_menu()

    log("---- Seleccionar Cliente ----")
    ui.select_client_or_abort(data.header["cliente_nit"])

    # Parada opcional por configuración
    if ui.cfg["siigo"]["behavior"].get("stop_after_client_selection", False):
        log("STOP: Detenido tras seleccionar cliente (config.behavior.stop_after_client_selection=true)")
        return

    # 2) Ítems
    items = data.items
    if ui.cfg["siigo"]["behavior"].get("only_first_item", False):
        items = items[:1]

    log(f"---- Llenar ítems ({len(items)}) ----")
    ui.add_item_rows_exact(items)

    # Salida limpia del grid por si quedó algún editor abierto
    try:
        ui.commit_row_edits()
    except Exception:
        pass

    if ui.cfg["siigo"]["behavior"].get("stop_before_save", False):
        log("STOP: Detenido antes de Guardar (config.behavior.stop_before_save=true)")
        return

    # Guardar (limpio)
    try:
        ui._wait_overlay_gone(timeout_ms=1500)  # por si quedó un spinner
    except Exception:
        pass

    
    
    save_btn = ui.get_save_button()
    save_btn.scroll_into_view_if_needed()
    save_btn.click()

    # Espera ciega post-guardar (sin verificar toasts/URL)
    ui.wait_after_save_blind()
    log("Guardado ejecutado.")
