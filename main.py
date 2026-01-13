from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import time
import pandas as pd

URL = input("Enter The Playlist ID: ")
FILE_NAME = input("Enter The File Name: ")

PLAYLIST_URL = f"https://open.spotify.com/playlist/{URL}"
OUTPUT_FILE = f"{FILE_NAME}.csv"

# ========== HEADLESS BROWSER ==========
options = webdriver.ChromeOptions()
options.add_argument("--headless=new")
options.add_argument("--window-size=1920,1080")
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
driver.get(PLAYLIST_URL)

time.sleep(10)

# ========== SCRAPER ==========
all_songs = set()
stable_rounds = 0

while True:
    tracks = driver.find_elements(By.XPATH, "//div[@data-testid='tracklist-row']")

    before = len(all_songs)

    for track in tracks:
        try:
            song = track.find_element(By.XPATH, ".//div[@aria-colindex='2']//a").text.strip()
            album = track.find_element(By.XPATH, ".//div[@aria-colindex='3']//a").text.strip()

            if song and album:
                all_songs.add((song, album))
        except:
            pass

    after = len(all_songs)
    print("Collected:", after)

    driver.execute_script("arguments[0].scrollIntoView({block:'end'});", tracks[-1])
    time.sleep(2)

    if after == before:
        stable_rounds += 1
    else:
        stable_rounds = 0

    if stable_rounds >= 4:
        break

print("Final:", len(all_songs))

# ========== SAVE ==========
df = pd.DataFrame(list(all_songs), columns=["Song", "Album"])
df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")

print("Saved:", OUTPUT_FILE)
driver.quit()
