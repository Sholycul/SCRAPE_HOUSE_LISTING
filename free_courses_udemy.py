from selenium import webdriver
from selenium.webdriver.common.by import By
import time, csv, os
from datetime import datetime

base_url = "https://www.udemy.com/courses/free/"

driver = webdriver.Chrome()
driver.get(base_url)

time.sleep(30)  # wait for the page to load

filename = 'free_courses.csv'

file_exists = os.path.exists(filename)

f = open(filename, "a", newline="", encoding="utf-8")
writer = csv.writer(f)

if not file_exists or os.path.getsize(filename) == 0:
    header = ["Name", "Rating", "Number of reviews", "Length", "Level", "Link"]
    writer.writerow(header)


courses_link = []
courses = driver.find_elements(By.CLASS_NAME, "course-list_container__yXli8")

for course in courses:
    try:
        link = course.find_element(By.CSS_SELECTOR, 'a').get_attribute('href')
        # courses_link.append(link)

        course_name = course.find_element(By.CSS_SELECTOR, '.ud-sr-only span[1]').text.strip()
        course_rating = course.find_element(By.CSS_SELECTOR, '.ud-sr-only span[2]').text.strip()
        course_reviews = course.find_element(By.CSS_SELECTOR, '.ud-sr-only span[3]').text.strip()
        course_length = course.find_element(By.CSS_SELECTOR, '.ud-sr-only span[4]').text.strip()
        course_level = course.find_element(By.CSS_SELECTOR, '.ud-sr-only span[5]').text.strip()


    except:
        continue

    writer.writerow([course_name, course_rating, course_reviews, course_length, course_level, link])
print(f"Found {len(courses_link)} courses on page")














time.sleep(5)


driver.close()