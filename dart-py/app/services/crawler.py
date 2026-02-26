from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from sqlalchemy.orm import Session
from ..models import Player
from ..database import SessionLocal
from concurrent.futures import ThreadPoolExecutor
import time

BASE_URL = "https://addardosgalicia.es"

def get_driver(headless=True):
    chrome_options = Options()
    if headless:
        chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--log-level=3")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    return driver


def crawl_player_range(start_id, end_id, step, max_missing=50):
    """Crawlea IDs intercalados: start_id, start_id+step, ..."""
    driver = get_driver()
    wait = WebDriverWait(driver, 5)
    db: Session = SessionLocal()

    consecutive_missing = 0

    try:
        for player_id in range(start_id, end_id + 1, step):
            if db.query(Player).filter(Player.id == player_id).first():
                print(f"Jugador {player_id} ya existe, saltando...")
                continue

            url = f"{BASE_URL}/hayba_date/jugadores/JUG_{player_id}.html"
            try:
                driver.get(url)
                tabla = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "taula_jugador")))
            except:
                print(f"No existe jugador {player_id}")
                consecutive_missing += 1
                if consecutive_missing >= max_missing:
                    print(f"{max_missing} jugadores consecutivos no encontrados. Hilo {start_id} detiene crawling.")
                    break
                continue

            consecutive_missing = 0  # reset

            # Extraer datos
            try:
                filas = tabla.find_elements(By.TAG_NAME, "tr")
                tds_info = filas[3].find_elements(By.TAG_NAME, "td")
                ficha = int(tds_info[0].text.strip())
                name = tds_info[1].text.strip()

                tds_mote = filas[5].find_elements(By.TAG_NAME, "td")
                nickname = tds_mote[1].text.strip().replace('"', '')

                try:
                    img_tag = tabla.find_element(By.TAG_NAME, "img")
                    photo_url = img_tag.get_attribute("src")
                except:
                    photo_url = None

                player = Player(id=ficha, name=name, nickname=nickname, photo=photo_url)
                db.merge(player)
                db.commit()
                print(f"Jugador {ficha} - {name} añadido")
                time.sleep(0.2)
            except Exception as e:
                print(f"Error extrayendo datos jugador {player_id}: {e}")
                continue
    finally:
        db.close()
        driver.quit()


def crawl_all_players(start_id=1, end_id=2000, max_workers=5):
    """Crawlea todos los jugadores usando hilos y múltiples rangos"""
    """Crawlea usando hilos intercalados según step"""
    from concurrent.futures import ThreadPoolExecutor

    print(f"Iniciando crawling de jugadores {start_id} a {end_id} con {max_workers} hilos intercalados...")

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        for i in range(max_workers):
            # Hilo i empieza en start_id+i, luego salta cada max_workers
            executor.submit(crawl_player_range, start_id+i, end_id, max_workers)

    print("Crawling finalizado en hilos intercalados.")