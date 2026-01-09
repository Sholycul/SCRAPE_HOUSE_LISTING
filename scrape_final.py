from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time, csv, re, os
from datetime import datetime

# time.sleep(2000)

driver = webdriver.Chrome()
driver.get("https://propertypro.ng/property-for-sale/house")
time.sleep(1)  # wait for the page to load

base_url = "https://www.propertypro.ng/property-for-sale/house"

# === NEW: Tracking setup ===
progress_file = "progress_v6.txt"
start_page = 925
row_count = 0
file_index = 1

if os.path.exists(progress_file):
    with open(progress_file, "r") as f:
        line = f.read().strip().split(",")
        if len(line) == 3:
            start_page = int(line[0])
            row_count = int(line[1])
            file_index = int(line[2])
    print(f"Resuming from page {start_page}, row {row_count}, file {file_index}")

# === UPDATED: CSV creation/append ===
def new_csv(index):
    filename = f"property_listings_{index}.csv"
    file_exists = os.path.exists(filename)

    f = open(filename, "a", newline="", encoding="utf-8")
    writer = csv.writer(f)

    # Only write header if file does not exist or is empty
    if not file_exists or os.path.getsize(filename) == 0:
        header = ["Title", "Price", "Location", "Property_id", "Bedrooms", "Bathrooms", "Toilets", "Agent_phone", "URL", "Description"]
        writer.writerow(header)

    return f, writer

csv_file, writer = new_csv(file_index)

# === Your original code starts ===
for page in range(start_page, 1000):  # <-- change 50 to the number of pages you want
    print(f"Scraping page {page} ...")
    url = f"{base_url}?page={page}"
    driver.get(url)
    time.sleep(1)

    # Collect property links
    property_links = []
    listings = driver.find_elements(By.CLASS_NAME, "property-listing")
    for listing in listings:
        try:
            link = listing.find_element(By.CSS_SELECTOR, ".pl-title a").get_attribute("href")
            property_links.append(link)
        except:
            continue

    print(f" Found {len(property_links)} listings on page {page}")

    # Scrape each property
    for link in property_links:
        try:
            driver.execute_script("window.open(arguments[0]);", link)
            driver.switch_to.window(driver.window_handles[1])
            time.sleep(1)

            # Title
            try:
                title = driver.find_element(By.CLASS_NAME, "page-heading").text.strip()
            except:
                title = "N/A"

            # Price
            try:
                price = driver.find_element(By.CLASS_NAME, "pricing").text.strip()
            except:
                price = "N/A"

            # Bedrooms, Bathrooms, Toilets
            bedrooms = bathrooms = toilets = "N/A"
            try:
                features = driver.find_elements(By.CSS_SELECTOR, ".property-pros li")
                for feat in features:
                    text = feat.text.strip()
                    if "Bed" in text:
                        bedrooms = text
                    elif "Bath" in text:
                        bathrooms = text
                    elif "Toilet" in text:
                        toilets = text
            except:
                pass

            # Location
            try:
                location = driver.find_element(By.XPATH, "/html/body/section[3]/div/div/div[1]/div[3]/p").text.strip()
            except:
                location = "N/A"

            # Property ID
            try:
                property_id = driver.find_element(By.CLASS_NAME, "pid").text.split(":")[-1].strip()
            except:
                property_id = "N/A"

            # Phone
            try:
                phone_elem = driver.find_element(By.CLASS_NAME, "numb numbshowed d-none")
                phone = phone_elem.text.strip()
                if not phone:
                    try:
                        phone_element = driver.find_element(By.CSS_SELECTOR, "a[href^='tel:']")
                        phone = phone_element.get_attribute("href").replace("tel:", "")
                    except:
                        phone = "NA"
            except:
                phone = "NA"

            # Description
            try:
                desc_elem = driver.find_element(By.CSS_SELECTOR, "div.des-inner.font-16.line-paragraph")
                raw_desc = desc_elem.text.strip()

                if raw_desc:
                    # Replace all newline/tab with space first
                    desc = raw_desc.replace("\r", " ").replace("\n", " ").replace("\t", " ")

                    # Allow only letters, numbers, space, dot, comma, underscore
                    desc = re.sub(r"[^A-Za-z0-9.,_ ]+", " ", desc)

                    # Collapse multiple spaces into one
                    desc = re.sub(r"\s+", " ", desc)

                    # Trim spaces
                    desc = desc.strip()
                else:
                    desc = "N/A"

            except Exception:
                desc = "N/A"


            url = driver.current_url
            # Sleep to avoid overloading the website
            time.sleep(1)  # Vary sleep between 5-10 seconds

            # === NEW: Write row + chunking ===
            writer.writerow([title, price, location, property_id, bedrooms, bathrooms, toilets, phone, url, desc])
            row_count += 1

            if row_count % 500 == 0:
                csv_file.close()
                file_index += 1
                csv_file, writer = new_csv(file_index)

            # === NEW: Save progress ===
            # Append progress info with timestamp and details, do not overwrite
            with open(progress_file, "a", encoding="utf-8") as f:
                f.write(
                    f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] "
                    f"Page: {page}, Row: {row_count}, File: {file_index}, "
                    f"Last URL: {link}\n"
                )

        except Exception as e:
            print(f" Error scraping {link}: {e}")

        finally:
            # After scraping the detail tab
            if len(driver.window_handles) > 1:
                driver.close()
                driver.switch_to.window(driver.window_handles[0])

csv_file.close()
driver.quit()
print("✅ Done scraping")
