
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
from datetime import datetime
import time
import os

# ================= CONFIGURACIÓN =================
ruta_guardado = r"D:\MASTER ANÁLISIS DE DATOS\3.PROGRAMACION CON PYTHON\WEB SCRAPING\DIA"
os.makedirs(ruta_guardado, exist_ok=True)

options = Options()
options.add_argument("--start-maximized")


driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

data = []

# Lista de categorías
categorias = [
    {"nombre": "Frutas", "url": "https://www.dia.es/frutas/c/L105"},
    {"nombre": "Verduras", "url": "https://www.dia.es/verduras/c/L104"},
    {"nombre": "Carnes", "url": "https://www.dia.es/carnes/c/L102"},
    {"nombre": "Pescados y mariscos", "url": "https://www.dia.es/pescados-y-mariscos/c/L103"},
    {"nombre": "Charcutería y quesos", "url": "https://www.dia.es/charcuteria-y-quesos/c/L101"},
    {"nombre": "Huevos, leche y mantequilla", "url": "https://www.dia.es/huevos-leche-y-mantequilla/c/L108"},
    {"nombre": "Panadería", "url": "https://www.dia.es/panaderia/c/L112"},
    {"nombre": "Bollería, repostería y azúcar", "url": "https://www.dia.es/bolleria-reposteria-y-azucar/c/L132"},
    {"nombre": "Galletas, cereales y mermeladas", "url": "https://www.dia.es/galletas-cereales-y-mermeladas/c/L111"},
    {"nombre": "Chocolates y golosinas", "url": "https://www.dia.es/chocolates-y-golosinas/c/L110"},
    {"nombre": "Platos preparados y pizzas", "url": "https://www.dia.es/platos-preparados-y-pizzas/c/L116"},
    {"nombre": "Yogures y postres", "url": "https://www.dia.es/yogures-y-postres/c/L113"},
    {"nombre": "Congelados", "url": "https://www.dia.es/congelados/c/L119"},
    {"nombre": "Arroz, pastas y legumbres", "url": "https://www.dia.es/arroz-pastas-y-legumbres/c/L106"},
    {"nombre": "Aceites, salsas y especias", "url": "https://www.dia.es/aceites-salsas-y-especias/c/L107"},
    {"nombre": "Conservas, caldos y cremas", "url": "https://www.dia.es/conservas-caldos-y-cremas/c/L114"},
    {"nombre": "Café, cacao e infusiones", "url": "https://www.dia.es/cafe-cacao-e-infusiones/c/L109"},
    {"nombre": "Aperitivos y frutos secos", "url": "https://www.dia.es/aperitivos-y-frutos-secos/c/L115"},
    {"nombre": "Agua y refrescos", "url": "https://www.dia.es/agua-y-refrescos/c/L117"},
    {"nombre": "Zumos y smoothies", "url": "https://www.dia.es/zumos-y-smoothies/c/L127"},
    {"nombre": "Cervezas, vinos y licores", "url": "https://www.dia.es/cervezas-vinos-y-licores/c/L118"},
    {"nombre": "Limpieza y hogar", "url": "https://www.dia.es/limpieza-y-hogar/c/L122"},
    {"nombre": "Higiene y cuidado del cuerpo", "url": "https://www.dia.es/higiene-y-cuidado-del-cuerpo/c/L129"},
    {"nombre": "Cabello y perfumería", "url": "https://www.dia.es/cabello-y-perfumeria/c/L130"},
    {"nombre": "Salud y parafarmacia", "url": "https://www.dia.es/salud-y-parafarmacia/c/L131"},
    {"nombre": "Infantil", "url": "https://www.dia.es/infantil/c/L120"},
    {"nombre": "Mascotas", "url": "https://www.dia.es/mascotas/c/L123"},
]

try:
    for cat in categorias:
        print(f"Scraping → {cat['nombre']}")
        driver.get(cat['url'])
        time.sleep(5)

        # Scroll fuerte
        for _ in range(6):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(3)

        # Extraer productos
        productos = driver.find_elements(By.CSS_SELECTOR, "article.product, div[class*='product'], [data-product-id]")

        for prod in productos:
            try:
                nombre = prod.find_element(By.CSS_SELECTOR, "h3, h4, [class*='title'], [class*='name']").text.strip()
                if not nombre:
                    continue

                precio = ""
                try:
                    precio = prod.find_element(By.CSS_SELECTOR, "[class*='price'], strong, .precio").text.strip()
                except:
                    pass

                descripcion = ""
                try:
                    descripcion = prod.find_element(By.CSS_SELECTOR, "p, [class*='desc'], [class*='subtitle']").text.strip()
                except:
                    pass

                unidades = ""
                try:
                    unidades = prod.find_element(By.CSS_SELECTOR, "[class*='unit'], [class*='weight'], [class*='cantidad']").text.strip()
                except:
                    pass

                id_producto = ""
                try:
                    href = prod.find_element(By.TAG_NAME, "a").get_attribute("href")
                    if "/p/" in href:
                        id_producto = href.split("/p/")[-1].split("/")[0]
                except:
                    pass

                data.append({
                    "categoría": cat['nombre'],
                    "nombre": nombre,
                    "descripcion": descripcion,
                    "precio": precio,
                    "unidades": unidades,
                    "fecha_de_insercion": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "id_producto": id_producto
                })
            except:
                continue

except Exception as e:
    print(f"Error: {e}")
finally:
    driver.quit()

# ================= GUARDAR =================
df = pd.DataFrame(data)
print("\n" + "="*70)
print(f" TOTAL PRODUCTOS EXTRAÍDOS: {len(df)}")

if not df.empty:
    print(df.head(10))
    csv_path = os.path.join(ruta_guardado, "dia_productos.csv")
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    print(f"Archivos guardados en: {ruta_guardado}")