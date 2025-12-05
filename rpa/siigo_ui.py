# import os, re, time
# from dotenv import load_dotenv
# from rpa.utils import log
# class SiigoUI:
#     def __init__(self, page, cfg):
#         self.page = page; self.cfg = cfg; self.sel = cfg["siigo"]["selectors"]
    
    
#     def logout_if_logged_in(self) -> bool:
#         """
#         Cierra sesión si hay una sesión abierta, sin navegar ni forzar rutas.
#         Devuelve True si cerró sesión; False si ya estabas en login o no encontró sesión.
#         """
#         page = self.page

#         # 0) Si ya estamos en login, nada que hacer
#         try:
#             login_inp = page.locator("#siigoSignInName").first
#             if login_inp.count() > 0 and login_inp.is_visible():
#                 return False
#         except Exception:
#             pass

#         # 1) Esperar un poco a que cargue ALGO (header o login), sin navegar
#         wait_ms = int(self.cfg["siigo"]["behavior"].get("wait_login_or_header_ms", 6000))
#         t0 = time.time()
#         menu_host = page.locator("siigo-header-user-tab").first

#         while (time.time() - t0) * 1000 < wait_ms:
#             # si aparece el login durante la espera, salir
#             try:
#                 if login_inp.count() > 0 and login_inp.is_visible():
#                     return False
#             except Exception:
#                 pass

#             # si apareece el header, intentamos abrir el menú
#             if menu_host.count() > 0:
#                 break

#             page.wait_for_timeout(150)

#         # 2) Si no hay header, asumimos que no hay sesión
#         if menu_host.count() == 0:
#             return False

# # 3) Abrir el dropdown del usuario (sin navegar)
#         opened = False
#         try:
#             # Botón real: <siigo-button-atom> -> <button class="btn-element size-m">
#             menu_btn = menu_host.locator("siigo-button-atom").locator("button.btn-element.size-m").first
#             menu_btn.wait_for(state="visible", timeout=5000)
#             menu_btn.scroll_into_view_if_needed()
#             menu_btn.click()
#             opened = True
#         except Exception:
#             pass

#         if not opened:
#             try:
#                 # Fallback: clic al ícono caret dentro del mismo botón
#                 caret = menu_host.locator("siigo-button-atom").locator(".icon-element.fa-caret-down, .icon-element").first
#                 caret.click()
#                 opened = True
#             except Exception:
#                 pass

#         if not opened:
#             return False

#         # 4) Click en "Cerrar sesión"
#         try:
#             logout_btn = page.get_by_role("button", name=re.compile(r"Cerrar sesi[oó]n", re.I)).first
#             logout_btn.wait_for(state="visible", timeout=5000)
#             logout_btn.click()
#         except Exception:
#             try:
#                 page.get_by_text(re.compile(r"Cerrar sesi[oó]n", re.I), exact=False).first.click()
#             except Exception:
#                 return False  # no pudimos cerrar sesión

#         # 5) Esperar a que aparezca el login (sin navegar)
#         try:
#             page.locator("#siigoSignInName").first.wait_for(state="visible", timeout=10000)
#         except Exception:
#             # tolerante: puede tardar; si no aparece igual devolvemos True
#             pass

#         return True

#     # ——— dentro de class SiigoUI ———
# #----------------------------------PRUEBA HELPER HACIA ABAJO----------------------------------
#     def _items_grid(self):
#         """Tabla de ítems (la que tiene columnas 'Producto' y 'Descripción')."""
#         import re
#         return self.page.locator("table.table-hover").filter(
#             has_text=re.compile(r"\bProducto\b.*\bDescripción\b", re.S)
#         ).first

#     def _try_click_add_row(self) -> bool:
#         """
#         Intenta pulsar 'Agregar otro ítem' (o variantes) para crear una fila nueva.
#         Devuelve True si creyó haber clicado algo que agrega fila.
#         """
#         import re
#         p = self.page
#         selectors = [
#             # Texto directo (suele estar bajo la tabla, lado izquierdo)
#             p.get_by_text(re.compile(r"^\s*Agregar otro ítem\s*$", re.I)).first,
#             p.get_by_text(re.compile(r"^\s*Agregar otro item\s*$", re.I)).first,  # sin tilde por si acaso
#             # Botón con rol (por si viniera como button/link)
#             p.get_by_role("button", name=re.compile(r"Agregar.*ítem", re.I)).first,
#             p.get_by_role("link",   name=re.compile(r"Agregar.*ítem", re.I)).first,
#         ]
#         for loc in selectors:
#             try:
#                 if loc and loc.count() > 0:
#                     loc.scroll_into_view_if_needed()
#                     loc.click()
#                     return True
#             except Exception:
#                 pass
#         # Fallback: enfocarse en última fila y mandar Enter/ArrowDown (a veces genera nueva)
#         try:
#             grid = self._items_grid()
#             last = grid.locator("tbody tr").last
#             last.locator("td").last.click()
#             try: self.page.keyboard.press("Enter")
#             except: pass
#             try: self.page.keyboard.press("ArrowDown")
#             except: pass
#             return True
#         except Exception:
#             return False

#     def _ensure_row_exists(self, idx: int, timeout_ms: int = 4000) -> None:
#         """
#         Garantiza que exista la fila 'idx' (0-based). Si no existe, pulsa 'Agregar otro ítem'
#         las veces necesarias. Tolera re-render del grid.
#         """
#         p = self.page
#         grid = self._items_grid()
#         try:
#             # mientras NO exista tbody tr en índice idx, intenta crear
#             while True:
#                 try:
#                     grid.locator("tbody tr").nth(idx).wait_for(state="attached", timeout=800)
#                     return  # ya existe
#                 except Exception:
#                     pass
#                 # intentar agregar
#                 self._try_click_add_row()
#                 # pequeño respiro y re-resolver grid por si se re-montó en el DOM
#                 p.wait_for_timeout(200)
#                 grid = self._items_grid()
#                 # si sigue sin estar, esperamos un poquito más en cada ciclo
#                 try:
#                     grid.locator("tbody tr").nth(idx).wait_for(state="attached", timeout=timeout_ms)
#                     return
#                 except Exception:
#                     # loop y volvemos a intentar
#                     pass
#         except Exception:
#             # no abortamos: el caller decidirá si rompe o no
#             pass

# #----------------------------------PRUEBA HELPER HACIA ARRIBA----------------------------------
#     def _wait_overlay_gone(self, timeout_ms: int = 8000) -> None:
#         """
#         Waits for the overlay to disappear.

#         Args:
#             timeout_ms (int): The timeout in milliseconds.

#         Returns:
#             None
#         """
#         p = self.page
#         overlay = p.locator(
#             ".loading-spinner, .loading-spinner__spinner, .siigo-progress, "
#             ".dx-loadpanel, .dx-overlay-shader, .dx-loadpanel-content"
#         )
#         try:
#             overlay.first.wait_for(state="hidden", timeout=timeout_ms)
#         except Exception:
#             pass
    
    
    
    
    
#     def login_if_needed(self):
#         load_dotenv()
#             # Cerrar sesión si ya hay una activa (seguro y no rompe si no hay sesión)
#         try:
#             self.logout_if_logged_in()
#         except Exception:
#             pass
#         # try:
#         #     self._wait_overlay_gone(timeout_ms=int(self.cfg["siigo"]["behavior"].get("wait_after_submit_ms", 2500)))
#         # except Exception:
#         #     pass
        
#         if not self.cfg["siigo"]["behavior"]["auto_login"]:
#             time.sleep(self.cfg["run"]["wait_after_login_ms"]/1000.0); return
#         user=os.getenv("SIIGO_USER"); pwd=os.getenv("SIIGO_PASS")
#         if not user or not pwd: raise RuntimeError("Faltan SIIGO_USER/SIIGO_PASS en .env")
#         try:
#             email_in = self.page.locator("#siigoSignInName")
#             pass_in  = self.page.locator("#siigoPassword")
#             email_in.fill(user); pass_in.fill(pwd)
#             self.page.get_by_role("button", name="Continuar").click()
#             time.sleep(self.cfg["siigo"]["behavior"]["wait_after_submit_ms"]/1000.0)
#         except Exception: pass
#         if self.cfg["siigo"]["behavior"].get("totp_enabled", False):
#             try:
#                 import pyotp
#                 secret=os.getenv("SIIGO_TOTP_SECRET"); code=pyotp.TOTP(secret).now()
#                 self.page.get_by_label(re.compile(self.sel["totp_input_label_regex"])).fill(str(code))
#                 self.page.get_by_role("button", name=re.compile(self.sel["totp_verify_button_regex"])).click()
#                 time.sleep(self.cfg["siigo"]["behavior"]["wait_after_submit_ms"]/1000.0)
#             except Exception as e: log(f"TOTP no aplicado: {e}")
#     def open_new_quote_via_menu(self):
#         self.page.get_by_role("button", name=re.compile(self.sel["create_button_text_regex"])).click()
#         self.page.get_by_role("link", name=re.compile(self.sel["quote_menu_text_regex"])).click()
#         self.page.get_by_text(re.compile(self.sel["new_quote_heading_regex"])).wait_for()
#         log("Formulario 'Nueva Cotización' abierto.")
        


#     def select_client_or_abort(self, cliente_nit):
#         """
#         Selecciona el cliente por NIT con tipeo 'humano' (pausas naturales).
#         - Tipea con delay y micro-pausas entre grupos de dígitos
#         - Espera el dropdown DENTRO del componente de cliente
#         - Selecciona la opción que contenga el NIT o la primera disponible
#         - Fallback por teclado si el click falla
#         """
#         import re
#         page = self.page

#         # ---- Timings (tuneables desde config.yaml; estos son defaults seguros) ----
#         char_delay_ms          = int(self.cfg["siigo"]["behavior"].get("type_client_char_delay_ms", 140))
#         interchunk_ms          = int(self.cfg["siigo"]["behavior"].get("type_client_interchunk_ms", 180))
#         wait_after_type_ms     = int(self.cfg["siigo"]["behavior"].get("wait_after_typing_client_ms", 550))
#         dd_appear_timeout_ms   = int(self.cfg["siigo"]["behavior"].get("client_dd_timeout_ms", 6000))
#         dd_poll_ms             = int(self.cfg["siigo"]["behavior"].get("client_dd_poll_interval_ms", 120))
#         wait_after_select_ms   = int(self.cfg["siigo"]["behavior"].get("wait_after_select_client_ms", 350))

#         digits = lambda s: re.sub(r"\D", "", str(s))
#         target = digits(cliente_nit)

#         # 1) Componente y input (SCOPED al cliente, evita confundir con 'Contacto')
#         box = page.locator("#siigoAutoCompleteClient, siigo-autocomplete#siigoAutoCompleteClient").first
#         box.wait_for(state="visible", timeout=10000)

#         inp = box.locator("input#autocomplete_autocompleteInput, input[placeholder='Buscar']").first
#         inp.wait_for(state="visible", timeout=8000)
#         try: inp.click()
#         except: box.click()

#         # 2) Limpieza robusta del input
#         def _clear():
#             try:
#                 # Primero, fill (si fuera input nativo)
#                 inp.fill("")
#                 return
#             except:
#                 pass
#             try:
#                 page.keyboard.down("Control"); page.keyboard.press("A"); page.keyboard.up("Control")
#             except:
#                 page.keyboard.down("Meta"); page.keyboard.press("A"); page.keyboard.up("Meta")
#             page.keyboard.press("Delete")

#         _clear()

#         # 3) Tipeo NATURAL del NIT: dígito a dígito con pausas por grupos
#         nit_str = str(cliente_nit).strip()
#         for i, ch in enumerate(nit_str, start=1):
#             inp.type(ch, delay=char_delay_ms)
#             # pausa breve cada 2–3 dígitos para permitir query incremental del backend
#             if i % 2 == 0:
#                 page.wait_for_timeout(interchunk_ms)

#         # pausa final para que renderice la lista
#         page.wait_for_timeout(wait_after_type_ms)

#         # 4) Esperar dropdown del MISMO componente (no global)
#         dd = box.locator(".autocompletecontainer, .suggestions, ul[role='listbox']").first
#         options = box.locator(
#             ".autocompletecontainer tr, .suggestions tr, ul[role='listbox'] li, div[role='option']"
#         )

#         waited = 0
#         while waited < dd_appear_timeout_ms:
#             if options.count() > 0:
#                 break
#             # nudge: espacio + backspace para disparar búsqueda si está “pensando”
#             try:
#                 inp.press(" "); inp.press("Backspace")
#             except:
#                 pass
#             page.wait_for_timeout(dd_poll_ms)
#             waited += dd_poll_ms

#         if options.count() == 0:
#             raise RuntimeError("No aparecieron sugerencias del cliente (dropdown).")

#         # 5) Elegir por NIT si existe; si no, primera opción
#         opt = options.filter(has_text=re.compile(re.escape(target))).first
#         if opt.count() == 0:
#             opt = options.first

#         # intenta click; si no, ArrowDown+Enter
#         selected = False
#         try:
#             try: opt.scroll_into_view_if_needed()
#             except: pass
#             try: opt.hover()
#             except: pass
#             opt.click()
#             selected = True
#         except:
#             try:
#                 inp.focus()
#                 page.keyboard.press("ArrowDown")
#                 page.keyboard.press("Enter")
#                 selected = True
#             except:
#                 pass

#         if not selected:
#             raise RuntimeError("No pude seleccionar el cliente del dropdown.")

#         # 6) Esperar cierre y estabilización
#         try:
#             dd.wait_for(state="hidden", timeout=4000)
#         except:
#             pass
#         page.wait_for_timeout(wait_after_select_ms)

#         # 7) Enfocar la 1ª fila, col #Producto (como ya hacías)
#         try:
#             page.locator("#quotation-grid tbody tr").first.locator("td").nth(0).click()
#         except:
#             grid = page.locator("table.table-hover").filter(
#                 has_text=re.compile(r"\bProducto\b.*\bDescripción\b", re.S)
#             ).first
#             grid.locator("tbody tr").first.locator("td").nth(0).click()



            
#     def add_item_rows_exact(self, items):
#         """
#         Agrega N ítems (200 si quieres) en la tabla de la Cotización.
#         Respeta tu flujo actual de: Producto -> Descripción -> Cantidad,
#         con los mismos selectores y timings que ya te funcionan.
#         """
#         import time, re
#         page = self.page

#         # Del .yaml (con valores por defecto si no existen)
#         wait_between = float(self.cfg["run"].get("wait_between_steps_ms", 400)) / 1000.0
#         dd_timeout_ms = int(self.cfg["siigo"]["behavior"].get("timeout_dropdown_ms", 10000))

#         def _sleep(s):
#             try: page.wait_for_timeout(int(s*1000))
#             except: time.sleep(s)

#         # ——— Para cada ítem del CSV ———
#         for idx, it in enumerate(items):
#             # Asegura que la fila 'idx' exista (crea con 'Agregar otro ítem' si hace falta)
#             self._ensure_row_exists(idx)

#             # Siempre re-capturar el grid/row porque Siigo re-renderiza
#             grid = self._items_grid()
#             row  = grid.locator("tbody tr").nth(idx)
#             row.scroll_into_view_if_needed()

#             # A) PRODUCTO → abrir editor y tipear código (rápido + scoped)
#             # ==============================
#             host = row.locator("siigo-autocomplete#editProduct, siigo-autocomplete").first
#             # foco en la celda para activar el componente
#             row.locator("td").first.click()
#             host.scroll_into_view_if_needed()

#             # input VISIBLE dentro del host (evita fantasmas)
#             prod_input = host.locator(
#                 "input#autocomplete_autocompleteInput:visible, input[placeholder='Buscar']:visible"
#             ).first
#             prod_input.wait_for(state="visible", timeout=1500)

#             # limpiar rápido
#             try:
#                 prod_input.click()
#             except: 
#                 pass
#             cleared = False
#             for mod in ("Control", "Meta"):
#                 try:
#                     page.keyboard.down(mod); page.keyboard.press("A"); page.keyboard.up(mod)
#                     page.keyboard.press("Delete"); cleared = True; break
#                 except:
#                     pass
#             if not cleared:
#                 try: prod_input.fill("")
#                 except: pass

#             # tipear el código con pausas cortas
#             code_str = str(it["producto_codigo"]).strip()
#             type_delay_ms = int(self.cfg["siigo"]["behavior"].get("type_char_delay_ms", 60))
#             for i, ch in enumerate(code_str, 1):
#                 prod_input.type(ch, delay=type_delay_ms)
#                 if i % 3 == 0:
#                     page.wait_for_timeout(80)
#             # === A) Producto: elegir opción rápido ===
#             # micro-espera para que pinten sugerencias
#             page.wait_for_timeout(int(self.cfg["siigo"]["behavior"].get("wait_after_typing_product_ms", 250)))

#             accepted = False

#             # 1) Enter directo suele seleccionar la primera sugerencia
#             try:
#                 prod_input.press("Enter")
#                 page.wait_for_timeout(100)
#                 accepted = True
#             except Exception:
#                 pass

#             # 2) Si aún no, click a la primera (scoped al host)
#             if not accepted:
#                 dd  = host.locator(".autocompletecontainer, .suggestions, ul[role='listbox']").first
#                 opts = dd.locator("tr, li[role='option'], div[role='option']")
#                 try:
#                     # intentamos matchear por código; si no, primera
#                     opt = opts.filter(has_text=re.compile(re.escape(code_str))).first
#                     if opt.count() == 0:
#                         opt = opts.first
#                     opt.wait_for(state="visible", timeout=int(self.cfg["siigo"]["behavior"].get("timeout_dropdown_ms", 1200)))
#                     opt.click()
#                     accepted = True
#                 except Exception:
#                     pass

#             # 3) Último recurso: ArrowDown + Enter
#             if not accepted:
#                 try:
#                     prod_input.focus()
#                     page.keyboard.press("ArrowDown")
#                     page.keyboard.press("Enter")
#                     accepted = True
#                 except Exception:
#                     pass

#             if not accepted:
#                 raise RuntimeError("No pude seleccionar el producto del dropdown.")

#             # cierre no bloqueante del DD
#             try:
#                 host.locator(".autocompletecontainer, .suggestions, ul[role='listbox']").first.wait_for(
#                     state="hidden", timeout=800
#                 )
#             except Exception:
#                 pass

#             # ==============================
#             # B) DESCRIPCIÓN → abrir editor fiable, limpiar y escribir  (tu versión robusta)
#             # ==============================
#             desc_cell = row.locator("td").nth(1)
#             editor_css_in_cell = (
#                 "textarea:not([hidden]):not([aria-hidden='true']), "
#                 "div[contenteditable='true']:not([contenteditable='false'])"
#             )
#             editor_css_global = "textarea#editDescription, textarea.form-control"

#             desc_inp = None
#             for _ in range(4):
#                 try: desc_cell.click()
#                 except: row.click()
#                 try: desc_cell.dblclick()
#                 except: pass

#                 try:
#                     cand = desc_cell.locator(editor_css_in_cell).first
#                     cand.wait_for(state="visible", timeout=800)
#                     desc_inp = cand
#                     break
#                 except: pass

#                 try:
#                     cand = page.locator(editor_css_global).first
#                     cand.wait_for(state="visible", timeout=1000)
#                     desc_inp = cand
#                     break
#                 except:
#                     for key in ("F2", "Enter", "Tab"):
#                         try: page.keyboard.press(key)
#                         except: pass
#                     page.wait_for_timeout(120)

#             if desc_inp is None:
#                 raise RuntimeError("No pude abrir el editor de DESCRIPCIÓN.")

#             # limpiar lo que haya
#             try:
#                 desc_inp.fill("")
#             except:
#                 try:
#                     page.keyboard.down("Control"); page.keyboard.press("A"); page.keyboard.up("Control")
#                 except:
#                     page.keyboard.down("Meta"); page.keyboard.press("A"); page.keyboard.up("Meta")
#                 page.keyboard.press("Delete")

#             page.wait_for_timeout(120)

#             type_delay_ms = int(self.cfg["siigo"]["behavior"].get("type_char_delay_ms", 70))
#             texto = str(it["descripcion_override"])
#             for i, ch in enumerate(texto, 1):
#                 desc_inp.type(ch, delay=type_delay_ms)
#                 if i % 8 == 0:
#                     page.wait_for_timeout(80)

#             # avanzar a Cantidad
#             page.wait_for_timeout(150)
#             try: desc_inp.press("Tab")
#             except: page.keyboard.press("Tab")
#             page.wait_for_timeout(180)

#             # ==============================
#             # C) CANTIDAD → editor numérico DX, limpiar y escribir (tu lógica)
#             # ==============================
#             # (re-resolve row por si hubo re-render)
#             row = self._items_grid().locator("tbody tr").nth(idx)
#             row.scroll_into_view_if_needed()

#             qty_host = row.locator("siigo-inputdecimal[formcontrolname='editQuantity']").first
#             qty_input = qty_host.locator(
#                 "input.dx-texteditor-input, input[role='spinbutton'], input[inputmode='decimal']"
#             ).first

#             focused = False
#             for _ in range(3):
#                 try:
#                     self.page.keyboard.press("Tab")
#                     self.page.wait_for_timeout(120)
#                     qty_input.wait_for(state="visible", timeout=700)
#                     focused = True
#                     break
#                 except:
#                     try:
#                         cell_qty = row.locator("td").nth(2)
#                         try: cell_qty.dblclick()
#                         except: cell_qty.click()
#                         qty_input.wait_for(state="visible", timeout=900)
#                         focused = True
#                         break
#                     except:
#                         pass
#             if not focused:
#                 raise RuntimeError("No pude abrir el editor de CANTIDAD.")

#             try: qty_input.click(); qty_input.focus()
#             except: pass
#             try: qty_input.click(click_count=3, delay=20)
#             except: pass

#             try:
#                 self.page.keyboard.down("Control"); self.page.keyboard.press("A"); self.page.keyboard.up("Control")
#             except:
#                 self.page.keyboard.down("Meta"); self.page.keyboard.press("A"); self.page.keyboard.up("Meta")
#             self.page.keyboard.press("Delete")

#             try:
#                 self.page.evaluate(
#                     """(el)=>{
#                         el.value='';
#                         el.dispatchEvent(new Event('input', {bubbles:true}));
#                         el.dispatchEvent(new Event('change', {bubbles:true}));
#                     }""",
#                     qty_input
#                 )
#             except: pass

#             self.page.wait_for_timeout(120)

#             type_delay_ms = int(self.cfg["siigo"]["behavior"].get("type_char_delay_ms", 70))
#             qty_str = str(int(float(it["cantidad"])))
#             for ch in qty_str:
#                 qty_input.type(ch, delay=type_delay_ms)

#             self.page.wait_for_timeout(120)

#             try: qty_input.press("Enter")
#             except: self.page.keyboard.press("Enter")

#             self.page.wait_for_timeout(150)
#             self.page.keyboard.press("Tab")  # mueve el foco

#             # ——— Commit suave fuera de la grilla (tu comportamiento actual) ———
#             self.page.wait_for_timeout(120)
#             self.page.get_by_text("Encabezado", exact=True).click()
#             self.page.wait_for_timeout(int(self.cfg["run"].get("wait_between_steps_ms", 400)))

#             # Si aún faltan ítems, preparamos la siguiente fila (crea si no existe)
#             if idx < len(items) - 1:
#                 self._ensure_row_exists(idx + 1)
            
            
#     # --- COMMIT de la fila: clic fuera de la grilla + espera ciega breve ---
# # --- COMMIT de la fila: clic fuera de la grilla + espera corta ---
#     def commit_row_edits(self):
#         """Quita el foc o de la grilla haciendo click FUERA de la tabla (esquinas/cabeceras)."""
#         page = self.page
#         pre_wait = int(self.cfg["siigo"]["behavior"].get("pre_save_wait_ms", 300))

#         app  = page.locator("#single-spa-application\\:quotation")
#         grid = page.locator("table.table-hover").first

#         # Asegura visibilidad
#         try:
#             app.scroll_into_view_if_needed()
#             grid.scroll_into_view_if_needed()
#         except Exception:
#             pass

#         bb_app  = app.bounding_box()
#         bb_grid = grid.bounding_box()

#         # 1) Intentos por coordenadas: esquinas del contenedor y zonas fuera de la tabla
#         candidates = []
#         if bb_app:
#             # Esquinas del contenedor de la app
#             candidates += [
#                 (bb_app["x"] + 8,                       bb_app["y"] + 8),                       # top-left
#                 (bb_app["x"] + bb_app["width"] - 8,     bb_app["y"] + 8),                       # top-right
#                 (bb_app["x"] + 8,                       bb_app["y"] + bb_app["height"] - 8),    # bottom-left
#                 (bb_app["x"] + bb_app["width"] - 8,     bb_app["y"] + bb_app["height"] - 8),    # bottom-right
#             ]
#         if bb_grid:
#             # A un costado de la tabla
#             candidates += [
#                 (bb_grid["x"] + bb_grid["width"] + 24, bb_grid["y"] + 6),  # derecha
#                 (bb_grid["x"] - 12,                    bb_grid["y"] + 6),  # izquierda
#             ]

#         def outside_grid(xy):
#             if not bb_grid:
#                 return True
#             x, y = xy
#             return not (bb_grid["x"] <= x <= bb_grid["x"] + bb_grid["width"] and
#                         bb_grid["y"] <= y <= bb_grid["y"] + bb_grid["height"])

#         for (x, y) in filter(outside_grid, candidates):
#             try:
#                 page.mouse.click(x, y)
#                 page.wait_for_timeout(pre_wait)
#                 if not self._is_grid_editing():
#                     return
#             except Exception:
#                 pass

#         # 2) Click en cabeceras/  reas neutras con texto
#         for loc in [
#             page.get_by_text("Encabezado", exact=True),
#             page.get_by_text("Condiciones Comerciales", exact=True),
#         ]:
#             try:
#                 loc.scroll_into_view_if_needed()
#                 loc.click()
#                 page.wait_for_timeout(pre_wait)
#                 if not self._is_grid_editing():
#                     return
#             except Exception:
#                 pass

#         # 3)  ltimos recursos: click en esquina del app y Escape
#         try:
#             if bb_app:
#                 page.mouse.click(bb_app["x"] + 4, bb_app["y"] + 4)
#                 page.wait_for_timeout(pre_wait)
#                 if not self._is_grid_editing():
#                     return
#         except Exception:
#             pass

#         try:
#             page.keyboard.press("Escape")
#             page.wait_for_timeout(pre_wait)
#         except Exception:
#             pass


#     # --- Botón Guardar correcto (no “Guardar y enviar…”) ---
#     def get_save_button(self):
#         """Devuelve el botón Guardar correcto (no el 'Guardar y enviar por email')."""
#         import re
#         page = self.page
#         app = page.locator("#single-spa-application\\:quotation")
#         btn = app.locator("button.heightButton.SiigoButton.SiigoButtonPrimary") \
#                 .filter(has_text=re.compile(r"^\s*Guardar\s*$")).first
#         if btn and btn.count() > 0:
#             return btn
#         # Fallback por rol/aria con texto exacto
#         return app.get_by_role("button", name=re.compile(r"^\s*Guardar\s*$")).first


#     # Si NO quieres verificación sofisticada, deja solo una espera ciega post-guardar:
#     def wait_after_save_blind(self):
#         """Espera ciega después del click en Guardar (sin verificar toasts/URL)."""
#         post_ms = int(self.cfg["siigo"]["behavior"].get("post_save_wait_ms", 2500))
#         self.page.wait_for_timeout(post_ms)



#     def set_first_product(self, codigo, descripcion, cantidad, valor_unit):
#     # Fila en edición
#         row = self.page.locator("tr#trEditRow, table tbody tr").first

#     # Celda "# Producto" → activar y tipear código
#         prod_cell = row.locator("td").nth(0)
#         prod_cell.click()
#         inp = prod_cell.locator("input#autocomplete_autocompleteInput[placeholder='Buscar'], input#autocomplete_autocompleteInput").first
#         inp.click()
#         try:
#             self.page.keyboard.press("Meta+A"); self.page.keyboard.press("Delete")
#         except:
#             self.page.keyboard.press("Control+A"); self.page.keyboard.press("Delete")
#         inp.type(str(codigo), delay=60)
#         self.page.wait_for_timeout(800)

#     # Seleccionar opción (tabla de sugerencias)
#         opt = self.page.locator(".suggestions tr, .autocompletecontainer tr").filter(has_text=str(codigo)).first
#         try:
#             opt.wait_for(state="visible", timeout=8000)
#             opt.click()
#         except:
#         # fallback: primera fila o teclado
#             try: self.page.locator(".suggestions tr, .autocompletecontainer tr").first.click()
#             except:
#                 self.page.keyboard.press("ArrowDown"); self.page.keyboard.press("Enter")

#     # Descripción
#         desc_inp = row.locator("td").nth(1).locator("textarea, input, div[contenteditable='true']").first
#         desc_inp.click(); self.page.keyboard.press("Meta+A"); self.page.keyboard.press("Delete")
#         desc_inp.type(str(descripcion))

#     # Cantidad
#         qty_inp = row.locator("td").nth(2).locator("input").first
#         qty_inp.click(); self.page.keyboard.press("Meta+A"); self.page.keyboard.press("Delete")
#         qty_inp.type(str(cantidad))

#     # Valor unitario
#         price_inp = row.locator("td").nth(3).locator("input").first
#         price_inp.click(); self.page.keyboard.press("Meta+A"); self.page.keyboard.press("Delete")
#         price_inp.type(str(valor_unit))



# # VAMOS A GUARDAR 
import os, re, time
from dotenv import load_dotenv
from rpa.utils import log

class SiigoUI:
    def __init__(self, page, cfg):
        self.page = page
        self.cfg = cfg
        self.sel = cfg["siigo"]["selectors"]
    
    def enable_perf_mode(self, block_images=True, block_media=True, block_fonts=False):
        """
        Speed mode: bloquea recursos pesados y desactiva animaciones/transiciones.
        Llamar una vez ANTES del login/navegación. No toca tu cfg.
        """
        p = self.page

        def _should_block(url, resource_type):
            if block_images and resource_type in ("image",):
                return True
            if block_media and resource_type in ("media",):
                return True
            if block_fonts and resource_type in ("font",):
                return True
            bad = ("googletagmanager", "google-analytics", "facebook.net",
                "hotjar", "segment", "newrelic", "sentry", "intercom")
            return any(b in url for b in bad)

        def handler(route):
            req = route.request
            try:
                if _should_block(req.url, req.resource_type):
                    return route.abort()
            except Exception:
                pass
            return route.continue_()

        try:
            p.route("**/*", lambda r: handler(r))
        except Exception:
            pass

        # Quita animaciones/transiciones (reduce layout y CPU)
        try:
            p.add_style_tag(content="""
                * { animation: none !important; transition: none !important; }
                html { scroll-behavior: auto !important; }
            """)
        except Exception:
            pass

    def apply_runtime_perf_hints(self):
        """
        Reducir RAM/CPU en ejecución sin cambiar tu launcher.
        - Cerrar pestañas extra si las hubiera.
        - Ajustar viewport a 1280x800 si no está definido.
        """
        try:
            ctx = self.page.context
            # Cerrar pestañas extra (conserva la actual)
            pages = list(ctx.pages)
            for p in pages:
                if p is not self.page:
                    try: p.close()
                    except Exception: pass
            # Ajustar viewport moderado si se puede
            try:
                self.page.set_viewport_size({"width": 1280, "height": 800})
            except Exception:
                pass
        except Exception:
            pass

    # ---------------- logout/login ----------------
    def logout_if_logged_in(self) -> bool:
        """
        Cierra sesion si hay una sesion abierta, sin navegar ni forzar rutas.
        Devuelve True si cerro sesion; False si ya estabas en login o no encontro sesion.
        """
        page = self.page

        # 0) si ya estamos en login, nada que hacer
        try:
            login_inp = page.locator("#siigoSignInName").first
            if login_inp.count() > 0 and login_inp.is_visible():
                return False
        except Exception:
            pass

        # 1) esperar un poco a que cargue ALGO (header o login), sin navegar
        timeouts = self.cfg["siigo"].get("timeouts", {})
        wait_ms = int(timeouts.get("locator", 6000))
        t0 = time.time()
        menu_host = page.locator("siigo-header-user-tab").first

        while (time.time() - t0) * 1000 < wait_ms:
            try:
                if login_inp.count() > 0 and login_inp.is_visible():
                    return False
            except Exception:
                pass
            if menu_host.count() > 0:
                break
            page.wait_for_timeout(150)

        if menu_host.count() == 0:
            return False

        # 3) abrir dropdown usuario
        opened = False
        try:
            menu_btn = menu_host.locator("siigo-button-atom").locator("button.btn-element.size-m").first
            menu_btn.wait_for(state="visible", timeout=5000)
            menu_btn.scroll_into_view_if_needed()
            menu_btn.click()
            opened = True
        except Exception:
            pass

        if not opened:
            try:
                caret = menu_host.locator("siigo-button-atom").locator(".icon-element.fa-caret-down, .icon-element").first
                caret.click()
                opened = True
            except Exception:
                pass

        if not opened:
            return False

        # 4) click "Cerrar sesion"
        try:
            logout_btn = page.get_by_role("button", name=re.compile(r"Cerrar sesi[oó]n", re.I)).first
            logout_btn.wait_for(state="visible", timeout=5000)
            logout_btn.click()
        except Exception:
            try:
                page.get_by_text(re.compile(r"Cerrar sesi[oó]n", re.I), exact=False).first.click()
            except Exception:
                return False

        # 5) esperar login
        try:
            page.locator("#siigoSignInName").first.wait_for(state="visible", timeout=10000)
        except Exception:
            pass
        return True

    def _wait_overlay_gone(self, timeout_ms: int = 8000) -> None:
        """Espera a que desaparezcan overlays/modales de carga."""
        p = self.page
        overlay = p.locator(
            ".loading-spinner, .loading-spinner__spinner, .siigo-progress, "
            ".dx-loadpanel, .dx-overlay-shader, .dx-loadpanel-content"
        )
        try:
            overlay.first.wait_for(state="hidden", timeout=timeout_ms)
        except Exception:
            pass

    def login_if_needed(self):
        load_dotenv()

        # Perf mode + hints — idempotente
        try:
            if not getattr(self, "_perf_enabled", False):
                self.enable_perf_mode(block_images=True, block_media=True, block_fonts=False)
                self._perf_enabled = True
        except Exception:
            pass
        try:
            self.apply_runtime_perf_hints()
        except Exception:
            pass

        # cerrar sesion si ya hay una activa (no rompe si no hay)
        try:
            self.logout_if_logged_in()
        except Exception:
            pass

        if not self.cfg["siigo"]["behavior"]["auto_login"]:
            time.sleep(self.cfg["run"]["wait_after_login_ms"] / 1000.0)
            return

        user = os.getenv("SIIGO_USER"); pwd = os.getenv("SIIGO_PASS")
        if not user or not pwd:
            raise RuntimeError("Faltan SIIGO_USER/SIIGO_PASS en .env")

        try:
            email_in = self.page.locator("#siigoSignInName")
            pass_in  = self.page.locator("#siigoPassword")
            email_in.fill(user); pass_in.fill(pwd)
            # botón continuar (regex de tu cfg)
            self.page.get_by_role("button", name=re.compile(self.sel.get("login_continue_button_regex", "Continuar"))).click()
            time.sleep(self.cfg["siigo"]["behavior"]["wait_after_submit_ms"] / 1000.0)
        except Exception:
            pass

        if self.cfg["siigo"]["behavior"].get("totp_enabled", False):
            try:
                import pyotp
                secret = os.getenv("SIIGO_TOTP_SECRET"); code = pyotp.TOTP(secret).now()
                self.page.get_by_label(re.compile(self.sel["totp_input_label_regex"])).fill(str(code))
                self.page.get_by_role("button", name=re.compile(self.sel["totp_verify_button_regex"])).click()
                time.sleep(self.cfg["siigo"]["behavior"]["wait_after_submit_ms"] / 1000.0)
            except Exception as e:
                log(f"TOTP no aplicado: {e}")

    def open_new_quote_via_menu(self):
        self.page.get_by_role("button", name=re.compile(self.sel["create_button_text_regex"])).click()
        self.page.get_by_role("link",   name=re.compile(self.sel["quote_menu_text_regex"])).click()
        self.page.get_by_text(re.compile(self.sel["new_quote_heading_regex"])).wait_for()
        log("Formulario 'Nueva Cotizacion' abierto.")

    # ---------------- grid helpers ----------------
    def _items_grid(self):
        """Tabla de items (columnas 'Producto' y 'Descripcion')."""
        return self.page.locator("table.table-hover").filter(
            has_text=re.compile(r"\bProducto\b.*\bDescripción\b", re.S)
        ).first

    def _try_click_add_row(self) -> bool:
        """Pulsa 'Agregar otro item' o genera fila nueva con teclado."""
        p = self.page
        selectors = [
            p.get_by_text(re.compile(r"^\s*Agregar otro ítem\s*$", re.I)).first,
            p.get_by_text(re.compile(r"^\s*Agregar otro item\s*$", re.I)).first,
            p.get_by_role("button", name=re.compile(r"Agregar.*ítem", re.I)).first,
            p.get_by_role("link",   name=re.compile(r"Agregar.*ítem", re.I)).first,
        ]
        for loc in selectors:
            try:
                if loc and loc.count() > 0:
                    loc.scroll_into_view_if_needed(); loc.click()
                    return True
            except Exception:
                pass
        try:
            grid = self._items_grid()
            last = grid.locator("tbody tr").last
            last.locator("td").last.click()
            try: self.page.keyboard.press("Enter")
            except Exception: pass
            try: self.page.keyboard.press("ArrowDown")
            except Exception: pass
            return True
        except Exception:
            return False

    def _ensure_row_exists(self, idx: int, timeout_ms: int = 4000) -> None:
        """Garantiza que exista la fila idx; si no, intenta crearla."""
        p = self.page
        grid = self._items_grid()
        try:
            while True:
                try:
                    grid.locator("tbody tr").nth(idx).wait_for(state="attached", timeout=800)
                    return
                except Exception:
                    pass
                self._try_click_add_row()
                p.wait_for_timeout(200)
                grid = self._items_grid()
                try:
                    grid.locator("tbody tr").nth(idx).wait_for(state="attached", timeout=timeout_ms)
                    return
                except Exception:
                    pass
        except Exception:
            pass

    # ---------------- cliente ----------------
    def _wait_client_suggestions(self, inp, scope, max_ms=None):
        """
        Espera a que aparezcan sugerencias del cliente con 'nudges' suaves para disparar la búsqueda.
        - scope: contenedor del componente (box) o page como fallback
        - inp: locator del input de cliente
        Devuelve True si detecta opciones; False si no.
        """
        p = self.page
        max_ms = int(self.cfg["siigo"].get("timeouts", {}).get("locator", 25000)) if max_ms is None else int(max_ms)
        poll = 180
        waited = 0

        role_name = self.sel.get("client_suggestion_role", "option")

        def _options_count():
            cnt = 0
            try:
                cnt = scope.locator(
                    ".autocompletecontainer tr, .suggestions tr, ul[role='listbox'] li, div[role='option']"
                ).count()
            except Exception:
                pass
            try:
                cnt = max(cnt, scope.get_by_role(role_name).count())
            except Exception:
                pass
            return cnt

        while waited < max_ms:
            try:
                if _options_count() > 0:
                    return True
            except Exception:
                pass

            # nudges suaves
            try:
                p.evaluate(
                    """(el)=>{
                        el.dispatchEvent(new Event('input', {bubbles:true}));
                        el.dispatchEvent(new KeyboardEvent('keyup', {bubbles:true, key:'End'}));
                        el.dispatchEvent(new Event('change', {bubbles:true}));
                    }""",
                    inp
                )
            except Exception:
                pass

            try:
                inp.focus()
                inp.press(" ")
                inp.press("Backspace")
            except Exception:
                pass

            try:
                self.page.keyboard.press("Tab")
                self.page.keyboard.press("Shift+Tab")
            except Exception:
                pass

            try:
                p.wait_for_load_state("networkidle", timeout=800)
            except Exception:
                pass

            p.wait_for_timeout(poll)
            waited += poll

        return False

    def select_client_or_abort(self, cliente_nit):
        """
        Selecciona el cliente por NIT con tipeo humano y espera ROBUSTA del dropdown.
        No agrega claves nuevas: reusa tus timeouts/behavior existentes.
        """
        import re
        page = self.page

        # Delays aún “humanos” pero con MÁS espera post-tipeo
        base = int(self.cfg["siigo"]["behavior"].get("wait_after_typing_product_ms", 250))
        char_delay_ms      = 80
        interchunk_ms      = 120
        wait_after_type_ms = max(base * 4, 1000)                       # ⬅️ más tiempo antes de chequear dropdown
        dd_timeout_ms      = min(18000, int(self.cfg["siigo"].get("timeouts", {}).get("locator", 25000)))  # ⬅️ +timeout

        # 1) Componente e input (scoped) o por label como fallback
        box = page.locator("#siigoAutoCompleteClient, siigo-autocomplete#siigoAutoCompleteClient").first
        if box.count() > 0:
            inp = box.locator("input#autocomplete_autocompleteInput, input[placeholder='Buscar']").first
            scope = box
        else:
            inp = page.get_by_label(re.compile(self.sel.get("client_input_by_label", "Cliente"), re.I)).first
            scope = page

        inp.wait_for(state="visible", timeout=8000)
        try:
            inp.click()
        except Exception:
            pass

        # 2) Limpiar input
        try:
            inp.fill("")
        except Exception:
            try:
                page.keyboard.down("Control"); page.keyboard.press("A"); page.keyboard.up("Control")
            except Exception:
                page.keyboard.down("Meta"); page.keyboard.press("A"); page.keyboard.up("Meta")
            page.keyboard.press("Delete")

        # 3) Tipeo NATURAL del NIT
        nit_str = str(cliente_nit).strip()
        for i, ch in enumerate(nit_str, start=1):
            inp.type(ch, delay=char_delay_ms)
            if i % 2 == 0:
                page.wait_for_timeout(interchunk_ms)

        # Pausa final para que arranque la búsqueda (más generosa)
        page.wait_for_timeout(wait_after_type_ms)

        # 4) Esperar las sugerencias con nudges (primer intento)
        if not self._wait_client_suggestions(inp, scope, max_ms=dd_timeout_ms):
            # Backoff: un respiro extra y segundo intento con timeout extendido
            page.wait_for_timeout(max(600, base * 2))
            try:
                page.wait_for_load_state("networkidle", timeout=1200)
            except Exception:
                pass
            if not self._wait_client_suggestions(inp, scope, max_ms=dd_timeout_ms + 6000):
                # Reintento final: re-escribir el último dígito y volver a esperar largo
                try:
                    inp.type(nit_str[-1], delay=60)
                    page.wait_for_timeout(300)
                except Exception:
                    pass
                if not self._wait_client_suggestions(inp, scope, max_ms=dd_timeout_ms + 6000):
                    raise RuntimeError("No aparecieron sugerencias del cliente (dropdown).")

        # 5) Selección de opción (por NIT si existe; si no, primera)
        role_name = self.sel.get("client_suggestion_role", "option")
        options = scope.locator(
            ".autocompletecontainer tr, .suggestions tr, ul[role='listbox'] li, div[role='option']"
        )
        if options.count() == 0:
            options = scope.get_by_role(role_name)

        target = re.sub(r"\D", "", nit_str)
        opt = options.filter(has_text=re.compile(re.escape(target))).first
        if opt.count() == 0:
            opt = options.first

        selected = False
        try:
            try: opt.scroll_into_view_if_needed()
            except Exception: pass
            opt.click()
            selected = True
        except Exception:
            try:
                inp.focus()
                page.keyboard.press("ArrowDown")
                page.keyboard.press("Enter")
                selected = True
            except Exception:
                pass

        if not selected:
            raise RuntimeError("No pude seleccionar el cliente del dropdown.")

        # 6) Esperar cierre y estabilización
        try:
            scope.locator(".autocompletecontainer, .suggestions, ul[role='listbox']").first.wait_for(
                state="hidden", timeout=4000
            )
        except Exception:
            pass
        page.wait_for_timeout(300)

        # 7) Enfocar la 1ª fila, col #Producto
        try:
            page.locator("#quotation-grid tbody tr").first.locator("td").nth(0).click()
        except Exception:
            grid = page.locator("table.table-hover").filter(
                has_text=re.compile(r"\bProducto\b.*\bDescripción\b", re.S)
            ).first
            grid.locator("tbody tr").first.locator("td").nth(0).click()

    # ---------------- edicion/estado grid ----------------
    def _is_grid_editing(self) -> bool:
        """Heuristica de edicion activa en el grid."""
        try:
            grid = self._items_grid()
        except Exception:
            return False
        p = self.page
        try:
            active = grid.locator(
                "input#autocomplete_autocompleteInput:visible, "
                "input[placeholder='Buscar']:visible, "
                "textarea:visible, "
                "div[contenteditable='true']:visible, "
                "input.dx-texteditor-input:visible, "
                "input[role='spinbutton']:visible"
            )
            return active.count() > 0
        except Exception:
            try:
                return p.locator("textarea:visible, input:visible, div[contenteditable='true']:visible").count() > 0
            except Exception:
                return False

    # ---------------- helpers producto ----------------
    def _confirm_product_selected(self, row, code_str, timeout_ms=2500) -> bool:
        """
        True si la celda #Producto refleja seleccion real (no input abierto).
        """
        p = self.page
        prod_td = row.locator("td").nth(0)
        end = time.time() + (timeout_ms / 1000.0)

        while time.time() < end:
            # text_content() (más barato que inner_text())
            try:
                txt = (prod_td.text_content(timeout=250) or "").strip()
            except Exception:
                txt = ""

            if txt and txt.lower() not in ("buscar",):
                if re.search(re.escape(str(code_str).strip()), txt):
                    return True
                if " - " in txt or len(txt) >= 3:
                    return True

            # no hay input visible en la celda
            try:
                visible_inputs = prod_td.locator(self.sel["item_producto_cell_input"])
                if visible_inputs.count() == 0:
                    return True
            except Exception:
                pass

            # dropdown global cerrado?
            try:
                p.locator(".autocompletecontainer, .suggestions, ul[role='listbox']").first.wait_for(
                    state="hidden", timeout=250
                )
                return True
            except Exception:
                pass

            p.wait_for_timeout(120)
        return False

    def _select_product_code(self, row, code_str, retries=2) -> bool:
        """
        Abre editor de producto en 'row', tipea el codigo y selecciona del dropdown.
        Confirma; reintenta si falla. Usa SOLO keys existentes.
        """
        p = self.page
        code_str = str(code_str).strip()
        input_sel = self.sel["item_producto_cell_input"]
        type_delay_ms = 50
        wait_after_type_ms = int(self.cfg["siigo"]["behavior"].get("wait_after_typing_product_ms", 250))
        dd_timeout_ms = min(3500, int(self.cfg["siigo"].get("timeouts", {}).get("locator", 25000)))
        prefer_sub = (self.cfg["siigo"]["behavior"].get("prefer_product_option_contains") or "").strip()

        for _attempt in range(retries + 1):
            # abrir editor
            prod_td = row.locator("td").nth(0)
            try: prod_td.click()
            except Exception: row.click()

            inp = row.locator(input_sel).first
            try:
                inp.wait_for(state="visible", timeout=1500)
            except Exception:
                # empujon
                for k in ("F2", "Enter"):
                    try: p.keyboard.press(k); break
                    except Exception: pass
                inp = row.locator(input_sel).first
                inp.wait_for(state="visible", timeout=1500)

            # limpiar
            try: inp.click()
            except Exception: pass
            cleared = False
            for mod in ("Control", "Meta"):
                try:
                    p.keyboard.down(mod); p.keyboard.press("A"); p.keyboard.up(mod)
                    p.keyboard.press("Delete"); cleared = True; break
                except Exception: pass
            if not cleared:
                try: inp.fill("")
                except Exception: pass

            # tipear
            for i, ch in enumerate(code_str, 1):
                inp.type(ch, delay=type_delay_ms)
                if i % 3 == 0:
                    p.wait_for_timeout(80)

            p.wait_for_timeout(wait_after_type_ms)

            accepted = False

            # 1) Enter directo (suele seleccionar primera)
            try:
                inp.press("Enter"); p.wait_for_timeout(120)
                accepted = True
            except Exception:
                pass

            # 2) click opcion (scoped a la fila o global si es overlay)
            if not accepted:
                dd_row  = row.locator(".autocompletecontainer, .suggestions, ul[role='listbox']").first
                dd_glob = p.locator(".autocompletecontainer, .suggestions, ul[role='listbox']").first
                dd = dd_row if dd_row.count() > 0 else dd_glob
                opts = dd.locator("tr, li[role='option'], div[role='option']")

                try:
                    dd.wait_for(state="visible", timeout=dd_timeout_ms)
                    # preferida por substring si aplica
                    if prefer_sub:
                        opt = opts.filter(has_text=re.compile(re.escape(prefer_sub), re.I)).first
                        if opt.count() == 0:
                            opt = opts.filter(has_text=re.compile(re.escape(code_str))).first
                    else:
                        opt = opts.filter(has_text=re.compile(re.escape(code_str))).first
                    if opt.count() == 0:
                        opt = opts.first
                    try: opt.scroll_into_view_if_needed()
                    except Exception: pass
                    opt.click()
                    accepted = True
                except Exception:
                    pass

            # 3) teclado
            if not accepted:
                try:
                    inp.focus()
                    p.keyboard.press("ArrowDown"); p.keyboard.press("Enter")
                    accepted = True
                except Exception:
                    pass

            if not accepted:
                continue

            # confirmar
            if self._confirm_product_selected(row, code_str, timeout_ms=2500):
                try:
                    p.locator(".autocompletecontainer, .suggestions, ul[role='listbox']").first.wait_for(
                        state="hidden", timeout=800
                    )
                except Exception:
                    pass
                return True

        return False

    # ---------------- ingreso de items ----------------
    def add_item_rows_exact(self, items):
        """
        Agrega N items en la tabla de la Cotizacion.
        Flujo: Producto -> Descripcion -> Cantidad.
        """
        page = self.page
        wait_between = float(self.cfg["run"].get("wait_between_steps_ms", 250)) / 1000.0
        type_delay_ms = max(40, int(self.cfg["siigo"]["behavior"].get("wait_after_typing_product_ms", 180) / 5))

        for idx, it in enumerate(items):
            # asegurar fila
            self._ensure_row_exists(idx)

            # recapturar grid/row por posibles re-renders
            grid = self._items_grid()
            row  = grid.locator("tbody tr").nth(idx)
            row.scroll_into_view_if_needed()

            # --- A) PRODUCTO: seleccion robusta ---
            ok = self._select_product_code(row, it["producto_codigo"], retries=2)
            if not ok:
                raise RuntimeError(f"No pude seleccionar el producto '{it['producto_codigo']}'")

            # --- B) DESCRIPCION ---
            try:
                desc_cell = row.locator(self.sel["item_desc_cell"])
            except Exception:
                desc_cell = row.locator("td").nth(1)

            editor_css = self.sel.get("item_desc_input", "textarea, input[type='text'], div[contenteditable='true']")
            desc_inp = None
            for _ in range(4):
                try: desc_cell.click()
                except Exception: row.click()
                try: desc_cell.dblclick()
                except Exception: pass
                try:
                    cand = desc_cell.locator(editor_css).first
                    cand.wait_for(state="visible", timeout=1000)
                    desc_inp = cand
                    break
                except Exception:
                    for key in ("F2", "Enter", "Tab"):
                        try: page.keyboard.press(key)
                        except Exception: pass
                    page.wait_for_timeout(120)

            if desc_inp is None:
                try:
                    cand = page.locator(editor_css).first
                    cand.wait_for(state="visible", timeout=1500)
                    desc_inp = cand
                except Exception:
                    raise RuntimeError("No pude abrir el editor de DESCRIPCION.")

            try:
                desc_inp.fill("")
            except Exception:
                try:
                    page.keyboard.down("Control"); page.keyboard.press("A"); page.keyboard.up("Control")
                except Exception:
                    page.keyboard.down("Meta"); page.keyboard.press("A"); page.keyboard.up("Meta")
                page.keyboard.press("Delete")

            page.wait_for_timeout(100)

            texto = str(it["descripcion_override"])
            for i, ch in enumerate(texto, 1):
                desc_inp.type(ch, delay=type_delay_ms)
                if i % 8 == 0:
                    page.wait_for_timeout(70)

            page.wait_for_timeout(120)
            try: desc_inp.press("Tab")
            except Exception: page.keyboard.press("Tab")
            page.wait_for_timeout(150)

            # --- C) CANTIDAD ---
            row = self._items_grid().locator("tbody tr").nth(idx)
            row.scroll_into_view_if_needed()

            qty_input = None
            try:
                qty_input = row.locator(self.sel["item_qty_input"]).first
                qty_input.wait_for(state="visible", timeout=1000)
            except Exception:
                qty_host = row.locator("siigo-inputdecimal[formcontrolname='editQuantity']").first
                qty_input = qty_host.locator(
                    "input.dx-texteditor-input, input[role='spinbutton'], input[inputmode='decimal']"
                ).first
                qty_input.wait_for(state="visible", timeout=1500)

            try:
                qty_input.click(); qty_input.focus()
            except Exception:
                pass
            try:
                qty_input.click(click_count=3, delay=20)
            except Exception:
                pass

            try:
                page.keyboard.down("Control"); page.keyboard.press("A"); page.keyboard.up("Control")
            except Exception:
                page.keyboard.down("Meta"); page.keyboard.press("A"); page.keyboard.up("Meta")
            page.keyboard.press("Delete")

            try:
                page.evaluate(
                    """(el)=>{
                        el.value='';
                        el.dispatchEvent(new Event('input', {bubbles:true}));
                        el.dispatchEvent(new Event('change', {bubbles:true}));
                    }""",
                    qty_input
                )
            except Exception:
                pass

            page.wait_for_timeout(100)

            qty_str = str(int(float(it["cantidad"])))
            for ch in qty_str:
                qty_input.type(ch, delay=type_delay_ms)

            page.wait_for_timeout(100)
            try: qty_input.press("Enter")
            except Exception: page.keyboard.press("Enter")

            page.wait_for_timeout(120)
            page.keyboard.press("Tab")  # mueve el foco

            # commit suave fuera de la grilla
            page.wait_for_timeout(100)
            page.get_by_text("Encabezado", exact=True).click()
            page.wait_for_timeout(int(self.cfg["run"].get("wait_between_steps_ms", 250)))

            if idx < len(items) - 1:
                self._ensure_row_exists(idx + 1)

    # ---------------- commit de fila ----------------
    def commit_row_edits(self):
        """Quita el foco de la grilla haciendo click FUERA de la tabla."""
        page = self.page
        pre_wait = 300  # constante local (sin keys nuevas)

        app  = page.locator("#single-spa-application\\:quotation")
        grid = page.locator("table.table-hover").first

        try:
            app.scroll_into_view_if_needed(); grid.scroll_into_view_if_needed()
        except Exception:
            pass

        # PRIMERO intentos baratos (headers neutros)
        for loc in [page.get_by_text("Encabezado", exact=True),
                    page.get_by_text("Condiciones Comerciales", exact=True)]:
            try:
                loc.scroll_into_view_if_needed(); loc.click(); page.wait_for_timeout(pre_wait)
                if not self._is_grid_editing(): return
            except Exception:
                pass

        # Si sigue editando, entonces calcular bounding boxes y hacer clic por coordenadas
        bb_app  = app.bounding_box()
        bb_grid = grid.bounding_box()

        candidates = []
        if bb_app:
            candidates += [
                (bb_app["x"] + 8,                   bb_app["y"] + 8),
                (bb_app["x"] + bb_app["width"] - 8, bb_app["y"] + 8),
                (bb_app["x"] + 8,                   bb_app["y"] + bb_app["height"] - 8),
                (bb_app["x"] + bb_app["width"] - 8, bb_app["y"] + bb_app["height"] - 8),
            ]
        if bb_grid:
            candidates += [
                (bb_grid["x"] + bb_grid["width"] + 24, bb_grid["y"] + 6),
                (bb_grid["x"] - 12,                    bb_grid["y"] + 6),
            ]

        def outside_grid(xy):
            if not bb_grid: return True
            x, y = xy
            return not (bb_grid["x"] <= x <= bb_grid["x"] + bb_grid["width"] and
                        bb_grid["y"] <= y <= bb_grid["y"] + bb_grid["height"])

        for (x, y) in filter(outside_grid, candidates):
            try:
                page.mouse.click(x, y); page.wait_for_timeout(pre_wait)
                if not self._is_grid_editing(): return
            except Exception:
                pass

        try:
            if bb_app:
                page.mouse.click(bb_app["x"] + 4, bb_app["y"] + 4)
                page.wait_for_timeout(pre_wait)
                if not self._is_grid_editing(): return
        except Exception:
            pass

        try:
            page.keyboard.press("Escape"); page.wait_for_timeout(pre_wait)
        except Exception:
            pass

    # ---------------- guardar ----------------
    def get_save_button(self):
        """Devuelve el boton Guardar correcto, usando tu regex configurado."""
        page = self.page
        app = page.locator("#single-spa-application\\:quotation")
        name_rx = re.compile(self.sel.get("save_button_text_regex", "Guardar"))
        btn = app.get_by_role("button", name=name_rx).first
        if btn and btn.count() > 0:
            return btn
        # fallback por texto
        alt = app.locator("button").filter(has_text=name_rx).first
        return alt

    def wait_after_save_blind(self):
        """Espera ciega post-guardar (simple)."""
        post_ms = int(self.cfg["siigo"]["behavior"].get("wait_after_submit_ms", 2500))
        self.page.wait_for_timeout(post_ms)

    def save_quote_and_wait(self):
        """
        Click en Guardar y espera señales solidas de fin:
        - overlay desaparece
        - toast 'guardad/cread/actualizad'
        - boton Guardar ciclo deshabilitado->habilitado
        - heading 'Nueva Cotizacion' desaparece
        """
        p = self.page
        btn = self.get_save_button()
        btn.wait_for(state="visible", timeout=8000)

        try: btn.scroll_into_view_if_needed()
        except Exception: pass
        btn.click()

        total_timeout_s = 20
        t0 = time.time()
        ok = False

        def _btn_disabled():
            try:
                b = self.get_save_button()
                return bool(
                    b.is_disabled() or
                    b.get_attribute("disabled") is not None or
                    (b.get_attribute("aria-disabled") or "").lower() == "true"
                )
            except Exception:
                return False

        try:
            self._wait_overlay_gone(timeout_ms=15000)
        except Exception:
            pass

        while time.time() - t0 < total_timeout_s:
            # toast
            try:
                toast = p.locator(".dx-toast-content, .dx-toast-message, .toast, .siigo-toast") \
                        .filter(has_text=re.compile(r"(guardad|cread|actualizad)", re.I)).first
                if toast and toast.count() > 0:
                    toast.wait_for(state="visible", timeout=300)
                    ok = True; break
            except Exception:
                pass

            # boton deshabilitado -> habilitado
            try:
                if _btn_disabled():
                    t1 = time.time()
                    while time.time() - t1 < 8:
                        if not _btn_disabled():
                            ok = True; break
                        p.wait_for_timeout(150)
                    if ok: break
            except Exception:
                pass

            # heading desaparece
            try:
                hdr_rx = re.compile(self.sel.get("new_quote_heading_regex", r"Nueva Cotización"))
                hdr = p.get_by_text(hdr_rx).first
                if hdr.count() == 0:
                    ok = True; break
                try:
                    hdr.wait_for(state="hidden", timeout=300)
                    ok = True; break
                except Exception:
                    pass
            except Exception:
                pass

            try: self._wait_overlay_gone(timeout_ms=1500)
            except Exception: pass

            try: p.wait_for_load_state("networkidle", timeout=1000)
            except Exception: pass

            p.wait_for_timeout(150)

        if not ok:
            raise RuntimeError("No hay confirmacion confiable de guardado (toast/overlay/heading/boton)")

    # ---------------- util rapido: primer producto ----------------
    def set_first_product(self, codigo, descripcion, cantidad, valor_unit):
        """
        Set rapido del primer producto en la fila editada (usa inputs directos).
        """
        row = self.page.locator("tr#trEditRow, table tbody tr").first

        # producto
        prod_cell = row.locator("td").nth(0)
        prod_cell.click()
        inp = prod_cell.locator(self.sel["item_producto_cell_input"]).first
        inp.click()
        try:
            self.page.keyboard.press("Meta+A"); self.page.keyboard.press("Delete")
        except Exception:
            self.page.keyboard.press("Control+A"); self.page.keyboard.press("Delete")
        inp.type(str(codigo), delay=60)
        self.page.wait_for_timeout(800)

        opt = self.page.locator(".suggestions tr, .autocompletecontainer tr").filter(has_text=str(codigo)).first
        try:
            opt.wait_for(state="visible", timeout=8000); opt.click()
        except Exception:
            try: self.page.locator(".suggestions tr, .autocompletecontainer tr").first.click()
            except Exception:
                self.page.keyboard.press("ArrowDown"); self.page.keyboard.press("Enter")

        # descripcion
        try:
            desc_cell = row.locator(self.sel["item_desc_cell"])
        except Exception:
            desc_cell = row.locator("td").nth(1)
        desc_inp = desc_cell.locator(self.sel["item_desc_input"]).first
        desc_inp.click()
        try:
            self.page.keyboard.press("Meta+A"); self.page.keyboard.press("Delete")
        except Exception:
            self.page.keyboard.press("Control+A"); self.page.keyboard.press("Delete")
        desc_inp.type(str(descripcion))

        # cantidad
        qty_inp = row.locator(self.sel["item_qty_input"]).first
        qty_inp.click()
        try:
            self.page.keyboard.press("Meta+A"); self.page.keyboard.press("Delete")
        except Exception:
            self.page.keyboard.press("Control+A"); self.page.keyboard.press("Delete")
        qty_inp.type(str(cantidad))

        # valor unitario (solo si tu flag edit_unit_price=True)
        if self.cfg["siigo"]["behavior"].get("edit_unit_price", False):
            price_inp = row.locator(self.sel["item_unit_value_input"]).first
            price_inp.click()
            try:
                self.page.keyboard.press("Meta+A"); self.page.keyboard.press("Delete")
            except Exception:
                self.page.keyboard.press("Control+A"); self.page.keyboard.press("Delete")
            price_inp.type(str(valor_unit))
