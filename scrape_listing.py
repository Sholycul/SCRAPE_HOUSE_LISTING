import cloudscraper
from bs4 import BeautifulSoup

scraper = cloudscraper.create_scraper()  # bypass Cloudflare
base_url = "https://www.propertypro.ng/property-for-sale/house"
url = "https://www.propertypro.ng/property-for-sale/house?page=1"
house_url = "https://propertypro.ng/property/2-bedroom-house-for-sale-lekki-phase-1-lekki-lagos-3NKST"

res = scraper.get(house_url)
soup = BeautifulSoup(res.text, "lxml")


phone_number = soup.find('a', class_="numb numbshowed d-none").text.strip()
print(f"Phone Number: {phone_number}")


# all_listings = soup.find_all("div", class_="property-listing")
# print(f"Found {len(all_listings)} listings")

# # save all listings to a text file
# with open("listings.html", "w", encoding="utf-8") as f:
#     for listing in all_listings:
#         f.write(str(listing))
#         f.write("\n" + "=" * 80 + "\n")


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
#             property_id = p_tag.get_text(strip=True) if p_tag else "N/A"
#         else:
#             price = "N/A"
#             property_id = "N/A"

#         # Write to file
#         f.write(f"Title: {title}\n")
#         f.write(f"Price: {price}\n")
#         f.write(f"Property ID: {property_id.strip('PID :')}\n")
#         f.write(f"URL: {base_url}{property_url}\n")
#         f.write("-" * 40 + "\n")

