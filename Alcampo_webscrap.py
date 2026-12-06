from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
from datetime import datetime
import time
import os

# ================= CONFIGURACIÓN =================
ruta_guardado = r"D:\MASTER ANÁLISIS DE DATOS\3.PROGRAMACION CON PYTHON\WEB SCRAPING\Alcampo"
os.makedirs(ruta_guardado, exist_ok=True)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
csv_filename = f"alcampo_productos_{timestamp}.csv"
csv_path = os.path.join(ruta_guardado, csv_filename)

options = Options()
options.add_argument("--start-maximized")
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option('useAutomationExtension', False)

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
wait = WebDriverWait(driver, 5)

driver.execute_script("document.body.style.zoom = '25%'")

data = []

categorias = [
    {"nombre": "Frescos", "url": "https://www.compraonline.alcampo.es/categories/frescos/OC2112?source=navigation"},
    {"nombre": "Leche, Huevos, Lácteos y Yogures", "url": "https://www.compraonline.alcampo.es/categories/leche-huevos-l%C3%A1cteos-yogures-y-bebidas-vegetales/OC16?source=navigation"},
    {"nombre": "Alimentación", "url": "https://www.compraonline.alcampo.es/categories/alimentaci%C3%B3n/OCC10?source=navigation"},
    {"nombre": "Desayuno y Merienda", "url": "https://www.compraonline.alcampo.es/categories/desayuno-y-merienda/OC10?source=navigation"},
    {"nombre": "Congelados", "url": "https://www.compraonline.alcampo.es/categories/congelados/OC200220183?source=navigation"},
    {"nombre": "Comida Preparada", "url": "https://www.compraonline.alcampo.es/categories/comida-preparada/OC20022018?source=navigation"},
    {"nombre": "Bebidas", "url": "https://www.compraonline.alcampo.es/categories/bebidas/OCC11?source=navigation"},
    {"nombre": "Droguería", "url": "https://www.compraonline.alcampo.es/categories/droguer%C3%ADa/OCC14?source=navigation"},
    {"nombre": "Perfumería", "url": "https://www.compraonline.alcampo.es/categories/perfumeria/OC70?source=navigation"},
    {"nombre": "Mascotas - Perros", "url": "https://www.compraonline.alcampo.es/categories/mascotas/comida-perros/OC0621?source=navigation"},
    {"nombre": "Mascotas - Gatos", "url": "https://www.compraonline.alcampo.es/categories/mascotas/comida-gatos/OC0624?source=navigation"},
]

def esperar_skeletons(driver, timeout=5):
    """Espera a que los skeletons visibles se conviertan en fop-wrapper reales."""
    fin = time.time() + timeout
    while time.time() < fin:
        skeletons = len(driver.find_elements(By.CSS_SELECTOR, "div[data-test='fop-skeleton']"))
        if skeletons == 0:
            return
        time.sleep(0.3)

def extraer_productos_visibles(driver, categoria, data_dict):
    """Extrae los productos actualmente en el DOM y los añade al diccionario (dedupe por id)."""
    productos_elem = driver.find_elements(By.CSS_SELECTOR, "div[data-test*='fop-wrapper']")
    for prod in productos_elem:
        try:
            nombre = prod.find_element(By.CSS_SELECTOR, "h3[data-test='fop-title']").text.strip()
            if not nombre or len(nombre) < 3:
                continue

            id_producto = ""
            try:
                link = prod.find_element(By.CSS_SELECTOR, "a[data-test='fop-product-link']")
                href = link.get_attribute("href")
                if "/products/" in href:
                    id_producto = href.split("/products/")[-1].split("/")[0]
            except:
                continue  # sin id no podemos deduplicar de forma fiable

            if not id_producto or id_producto in data_dict:
                continue  # ya lo tenemos

            precio = ""
            try:
                precio = prod.find_element(By.CSS_SELECTOR, "span[data-test='fop-price']").text.strip()
            except:
                pass

            unidades = ""
            try:
                unidades = prod.find_element(By.CSS_SELECTOR, "div[data-test='fop-size']").text.strip()
            except:
                pass

            marca = "Marca Externa"
            try:
                marca = prod.find_element(By.CSS_SELECTOR, "[class*='brand']").text.strip()
            except:
                if "alcampo" in nombre.lower():
                    marca = "ALCAMPO"

            data_dict[id_producto] = {
                "categoría": categoria,
                "nombre": nombre,
                "marca": marca,
                "precio": precio,
                "unidades": unidades,
                "fecha_de_insercion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "id_producto": id_producto
            }
        except:
            continue

def scroll_y_extraer(driver, categoria, data_dict, max_scrolls=300, pausa=0.6):
    print("   Iniciando scroll + extracción incremental...")
    scrolls = 0
    no_change = 0
    last_total = 0

    while scrolls < max_scrolls:
        driver.execute_script("window.scrollBy(0, 1200);")
        time.sleep(pausa)
        esperar_skeletons(driver, timeout=5)

        extraer_productos_visibles(driver, categoria, data_dict)

        total = len(data_dict)
        print(f"     Scroll {scrolls+1:3d} | Total acumulado únicos: {total}")

        if total == last_total:
            no_change += 1
        else:
            no_change = 0
            last_total = total

        # comprobar si llegamos al final real de la página
        altura_actual = driver.execute_script("return window.scrollY + window.innerHeight")
        altura_total = driver.execute_script("return document.body.scrollHeight")
        fin_pagina = altura_actual >= altura_total - 50

        if no_change >= 6 and fin_pagina:
            print("     Fin de página real detectado (sin cambios + scroll al fondo).")
            break
        elif no_change >= 15:
            print("     Sin cambios tras muchos intentos, se asume fin.")
            break

        try:
            btn = driver.find_element(By.XPATH, "//button[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'cargar') or contains(text(), 'Ver más')]")
            if btn.is_displayed():
                driver.execute_script("arguments[0].scrollIntoView(true);", btn)
                time.sleep(0.5)
                btn.click()
                time.sleep(2)
        except:
            pass

        scrolls += 1

    return scrolls, len(data_dict)

# ================= EJECUCIÓN =================
try:
    for cat in categorias:
        print(f"\n🚀 Scraping → {cat['nombre']}")
        driver.get(cat['url'])
        time.sleep(5)

        wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div[data-test*='fop-wrapper']")))

        productos_categoria = {}  # dict local: id_producto -> dict de datos
        scrolls, total = scroll_y_extraer(driver, cat['nombre'], productos_categoria, max_scrolls=300, pausa=0.6)
        print(f"   → Completado ({scrolls} scrolls) | {total} productos únicos en esta categoría")

        data.extend(productos_categoria.values())

except Exception as e:
    print(f"❌ Error: {e}")
finally:
    driver.quit()

# ================= GUARDAR =================
df = pd.DataFrame(data).drop_duplicates(subset=['id_producto'])
df = df[df['nombre'].str.len() > 0]

print("\n" + "="*80)
print(f"TOTAL PRODUCTOS EXTRAÍDOS: {len(df)}")
print("="*80)

if not df.empty:
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    print(f"✅ Archivo guardado: {csv_filename}")
    print(f"✅ Ruta: {csv_path}")
    print(df.head(10))
else:
    print(" ❌ No se extrajeron productos")