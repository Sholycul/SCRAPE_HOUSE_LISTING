# from selenium import webdriver
# from selenium.webdriver.chrome.service import Service
# from selenium.webdriver.common.by import By
# from bs4 import BeautifulSoup
# import time

# # Setup Chrome driver
# options = webdriver.ChromeOptions()
# options.add_argument("--headless")   # run in background
# options.add_argument("--disable-gpu")
# options.add_argument("--no-sandbox")
# options.add_argument("--window-size=1920,1080")

# # service = Service()  # path to your chromedriver
# driver = webdriver.Chrome(options=options)

# base_url = "https://www.propertypro.ng/property-for-sale/house" 

# # Go to first page
# url = f"{base_url}?page=1"
# driver.get(url)

# # wait for JS to load
# time.sleep(5)

# # Parse page source with BeautifulSoup
# soup = BeautifulSoup(driver.page_source, "lxml")

# all_listings = soup.find_all("div", class_="property-listing")
# print(f"Found {len(all_listings)} listings")

# with open("listings.txt", "w", encoding="utf-8") as f:
#     for listing in all_listings:
#         # Title
#         title_tag = listing.find("div", class_="pl-title")
#         title = title_tag.get_text(strip=True) if title_tag else "N/A"

#         property_url = title_tag.find("a")["href"] if title_tag and title_tag.find("a") else "N/A"

#         # Price + Property ID
#         price_div = listing.find("div", class_="pl-price")
#         if price_div:
#             h3_tag = price_div.find("h3")
#             p_tag = price_div.find("p")

#             price = h3_tag.get_text(strip=True) if h3_tag else "N/A"
#             property_id = p_tag.get_text(strip=True).replace("PID", "").strip() if p_tag else "N/A"
#         else:
#             price = "N/A"
#             property_id = "N/A"

#         # Write to file
#         f.write(f"Title: {title}\n")
#         f.write(f"Price: {price}\n")
#         f.write(f"Property ID: {property_id}\n")
#         f.write(f"URL: {base_url}{property_url}\n")
#         f.write("-" * 40 + "\n")

# driver.quit()


from selenium import webdriver
from selenium.webdriver.common.by import By
import time


driver = webdriver.Chrome()

driver.get("https://propertypro.ng/property-for-sale/house")

time.sleep(5)  # wait for the page to load

time.sleep(5)  # wait for JS to load listings

# Grab all property listings
all_listings = driver.find_elements(By.CLASS_NAME, "property-listing")
print(f"Found {len(all_listings)} listings")

with open("listings.txt", "w", encoding="utf-8") as f:
    for listing in all_listings:
        # Title & URL
        try:
            title_elem = listing.find_element(By.CLASS_NAME, "pl-title").find_element(By.TAG_NAME, "a")
            title = title_elem.text.strip()
            property_url = title_elem.get_attribute("href")
        except:
            title, property_url = "N/A", "N/A"

        # Price
        try:
            price = listing.find_element(By.CSS_SELECTOR, ".pl-price h3").text.strip()
        except:
            price = "N/A"

        # Property ID
        try:
            property_id = listing.find_element(By.CSS_SELECTOR, ".pl-price p").text.strip().replace("PID", "").strip()
        except:
            property_id = "N/A"

        # Write to file
        f.write(f"Title: {title}\n")
        f.write(f"Price: {price}\n")
        f.write(f"Property ID: {property_id}\n")
        f.write(f"URL: {property_url}\n")
        f.write("-" * 40 + "\n")

driver.quit()