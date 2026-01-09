from selenium import webdriver
from selenium.webdriver.common.by import By
import time, csv, os
from datetime import datetime

url = 'https://www.teacheron.com/tutors/online-childrens_english-tutors-in-nigeria'

driver = webdriver.Chrome()
driver.get(url)

time.sleep(3)  # wait for the page to load
start_page = 1

for page in range(start_page, 100):
    print(f"Scraping page {page} ...")

    page_url = f"{url}?p={page}"
    driver.get(page_url)

    time.sleep(3)  # wait for the page to load


    for i in range(1, 21):  # assuming there are 20 tutors per page
        # all 20 tutors are in a div with id="tutorOrJobSearchItemList" and each tutor is in a div with class="row margin-bottom-10 highlightDivOnHover"
        listings = driver.find_elements(By.CSS_SELECTOR, "#tutorOrJobSearchItemList .row.margin-bottom-10.highlightDivOnHover")
        for listing in listings:
            link = listing.find_element(By.TAG_NAME, "a").get_attribute("href")
            name = listing.find_element(By.XPATH, ".//span[@class='name']").text.strip()
            location = listing.find_element(By.XPATH, "//*[@id='tutorOrJobSearchItemList']/div[10]/div/div/div[2]/ul[2]/li[1]/span[2]").text.strip()
            profile = listing.find_element(By.CLASS_NAME, "lozad-custom-profile-img").text.strip()

            # Save to CSV
            file_exists = os.path.isfile('tutors.csv')
            with open('tutors.csv', 'a', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['Name', 'Location', 'Profile Link', 'Scrape Date']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                if not file_exists:
                    writer.writeheader()

                writer.writerow({
                    'Name': name,
                    'Location': location,
                    'Profile Link': link,
                    'Scrape Date': datetime.now().strftime('%Y-%m-%d')
                })
                if name.lower() == 'Bethel Ebikhere Eboziegbe'.lower():  # replace 'John Doe' with the specific name you are looking for
                    print(f"Found {name} at {link}")