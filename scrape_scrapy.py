import scrapy
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings
import cloudscraper
import csv
import re
import os
from datetime import datetime
from urllib.parse import urljoin, urlparse
import time
import logging
import random
from scrapy.spidermiddlewares.httperror import HttpError

# Disable excessive logging
logging.getLogger('scrapy').setLevel(logging.WARNING)
logging.getLogger('cloudscraper').setLevel(logging.WARNING)

class PropertyProSpider(scrapy.Spider):
    name = 'propertypro'
    
    # Progress tracking setup
    progress_file = "progress_v4.txt"
    start_page = 235  # Updated to match your progress
    row_count = 227   # Updated to match your progress
    file_index = 10   # Updated to match your progress
    
    custom_settings = {
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'CONCURRENT_REQUESTS': 5,  # Reduced to be less aggressive
        'DOWNLOAD_DELAY': 1,       # Increased delay to be more respectful
        'RETRY_TIMES': 5,
        'RETRY_HTTP_CODES': [403, 500, 502, 503, 504, 522, 524, 408, 429],
        'HTTPCACHE_ENABLED': False,
        'ROBOTSTXT_OBEY': False,
        'DOWNLOADER_MIDDLEWARES': {
            'scrapy.downloadermiddlewares.useragent.UserAgentMiddleware': None,
            'scrapy.downloadermiddlewares.retry.RetryMiddleware': None,
            'scrapy_fake_useragent.middleware.RandomUserAgentMiddleware': 400,
            'scrapy.downloadermiddlewares.retry.RetryMiddleware': 500,
        },
        'FAKEUSERAGENT_PROVIDERS': [
            'scrapy_fake_useragent.providers.FakeUserAgentProvider',
            'scrapy_fake_useragent.providers.FakerProvider',
            'scrapy_fake_useragent.providers.FixedUserAgentProvider',
        ],
    }
    
    if os.path.exists(progress_file):
        with open(progress_file, "r") as f:
            lines = f.readlines()
            if lines:
                # Get the last line which should have the latest progress
                last_line = lines[-1]
                if "Page:" in last_line:
                    # Extract page number from the progress line
                    match = re.search(r'Page: (\d+)', last_line)
                    if match:
                        start_page = int(match.group(1))
                        # Also try to extract row_count and file_index if available
                        row_match = re.search(r'Row: (\d+)', last_line)
                        if row_match:
                            row_count = int(row_match.group(1))
                        file_match = re.search(r'File: (\d+)', last_line)
                        if file_match:
                            file_index = int(file_match.group(1))
        print(f"Resuming from page {start_page}, row {row_count}, file {file_index}")
    
    # Initialize cloudscraper
    scraper = cloudscraper.create_scraper()
    
    # Base URL
    base_url = "https://propertypro.ng/property-for-sale/house"
    
    def start_requests(self):
        # Start from the saved page
        url = f"{self.base_url}?page={self.start_page}"
        yield scrapy.Request(url, callback=self.parse_listing_page, meta={'page': self.start_page})
    
    def parse_listing_page(self, response):
        # Check if we got blocked
        if response.status == 403 or "blocked" in response.text.lower() or "captcha" in response.text.lower():
            self.logger.warning(f"Blocked on page {response.meta['page']}. Retrying with cloudscraper...")
            
            # Use cloudscraper to bypass protection
            page = response.meta['page']
            url = f"{self.base_url}?page={page}"
            
            try:
                scraped_content = self.scraper.get(url).text
                # Create a new response from the scraped content
                from scrapy.http import HtmlResponse
                new_response = HtmlResponse(url=url, body=scraped_content, encoding='utf-8')
                return self._parse_listing_content(new_response)
            except Exception as e:
                self.logger.error(f"Cloudscraper failed: {e}")
                # Retry the request after a delay
                time.sleep(5)
                return response.request.replace(dont_filter=True)
        else:
            return self._parse_listing_content(response)
    
    def _parse_listing_content(self, response):
        current_page = response.meta['page']
        print(f"Scraping page {current_page} ...")
        
        # Extract property links
        property_links = response.css('.property-listing .pl-title a::attr(href)').getall()
        print(f" Found {len(property_links)} listings on page {current_page}")
        
        # Process each property
        for link in property_links:
            absolute_url = urljoin(self.base_url, link)
            yield scrapy.Request(
                absolute_url, 
                callback=self.parse_property, 
                meta={'page': current_page, 'url': absolute_url},
                errback=self.errback_httpbin,
                priority=1
            )
        
        # Go to next page
        if current_page < 500:  # Change 500 to the number of pages you want
            next_page = current_page + 1
            next_url = f"{self.base_url}?page={next_page}"
            yield scrapy.Request(
                next_url, 
                callback=self.parse_listing_page, 
                meta={'page': next_page},
                priority=0  # Lower priority for listing pages
            )
    
    def parse_property(self, response):
        # Check if we got blocked on property page
        if response.status == 403 or "blocked" in response.text.lower() or "captcha" in response.text.lower():
            self.logger.warning(f"Blocked on property page {response.url}. Retrying with cloudscraper...")
            
            try:
                scraped_content = self.scraper.get(response.url).text
                # Create a new response from the scraped content
                from scrapy.http import HtmlResponse
                response = HtmlResponse(url=response.url, body=scraped_content, encoding='utf-8')
            except Exception as e:
                self.logger.error(f"Cloudscraper failed for property: {e}")
                # Skip this property
                return None
        
        current_page = response.meta['page']
        url = response.meta['url']
        
        # Title
        title = response.css('.page-heading::text').get(default="N/A").strip()
        
        # Price
        price = response.css('.pricing::text').get(default="N/A").strip()
        
        # Bedrooms, Bathrooms, Toilets
        bedrooms = bathrooms = toilets = "N/A"
        features = response.css('.property-pros li::text').getall()
        for feat in features:
            text = feat.strip()
            if "Bed" in text:
                bedrooms = text
            elif "Bath" in text:
                bathrooms = text
            elif "Toilet" in text:
                toilets = text
        
        # Location
        location = response.xpath('/html/body/section[3]/div/div/div[1]/div[3]/p/text()').get(default="N/A")
        if location:
            location = location.strip()
        
        # Property ID
        property_id = response.css('.pid::text').get(default="N/A")
        if property_id != "N/A":
            property_id = property_id.split(":")[-1].strip()
        
        # Phone
        phone = "NA"
        try:
            # Try to extract using CSS selector
            phone_elem = response.css('.numb.numbshowed.d-none::text').get()
            if phone_elem and phone_elem.strip():
                phone = phone_elem.strip()
            else:
                # Try to extract from tel: link
                phone_link = response.css('a[href^="tel:"]::attr(href)').get()
                if phone_link:
                    phone = phone_link.replace("tel:", "")
        except:
            phone = "NA"
        
        # Description
        desc = "N/A"
        try:
            desc_elem = response.css('div.des-inner.font-16.line-paragraph ::text').getall()
            if desc_elem:
                raw_desc = " ".join(desc_elem).strip()
                if raw_desc:
                    # Replace all newline/tab with space first
                    desc = raw_desc.replace("\r", " ").replace("\n", " ").replace("\t", " ")
                    # Allow only letters, numbers, space, dot, comma, underscore
                    desc = re.sub(r"[^A-Za-z0-9.,_ ]+", " ", desc)
                    # Collapse multiple spaces into one
                    desc = re.sub(r"\s+", " ", desc)
                    # Trim spaces
                    desc = desc.strip()
        except Exception:
            desc = "N/A"
        
        # Prepare data row
        data = {
            'Title': title,
            'Price': price,
            'Location': location,
            'Property_id': property_id,
            'Bedrooms': bedrooms,
            'Bathrooms': bathrooms,
            'Toilets': toilets,
            'Agent_phone': phone,
            'URL': url,
            'Description': desc
        }
        
        # Save to CSV with chunking logic
        self.save_to_csv(data)
        
        # Update progress
        self.row_count += 1
        if self.row_count % 500 == 0:
            self.file_index += 1
        
        # Save progress to file
        with open(self.progress_file, "a", encoding="utf-8") as f:
            f.write(
                f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] "
                f"Page: {current_page}, Row: {self.row_count}, File: {self.file_index}, "
                f"Last URL: {url}\n"
            )
        
        # Add a small delay to be respectful to the server
        time.sleep(random.uniform(0.5, 1.5))
        
        return data
    
    def errback_httpbin(self, failure):
        # Log all failures
        self.logger.error(repr(failure))
        
        # Retry the request if it's a 403 error
        if failure.check(HttpError) and failure.value.response.status == 403:
            self.logger.warning(f"Retrying failed request: {failure.request.url}")
            return failure.request.replace(dont_filter=True)
    
    def save_to_csv(self, data):
        filename = f"property_listings_{self.file_index}.csv"
        file_exists = os.path.exists(filename)
        
        with open(filename, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            
            # Only write header if file does not exist or is empty
            if not file_exists or os.path.getsize(filename) == 0:
                header = ["Title", "Price", "Location", "Property_id", "Bedrooms", "Bathrooms", "Toilets", "Agent_phone", "URL", "Description"]
                writer.writerow(header)
            
            # Write data row
            writer.writerow([
                data['Title'],
                data['Price'],
                data['Location'],
                data['Property_id'],
                data['Bedrooms'],
                data['Bathrooms'],
                data['Toilets'],
                data['Agent_phone'],
                data['URL'],
                data['Description']
            ])

# Run the spider
if __name__ == "__main__":
    # Install required packages if not already installed
    try:
        from scrapy_fake_useragent import middleware
    except ImportError:
        print("Installing required packages...")
        os.system("pip install scrapy-fake-useragent")
    
    # Configure Scrapy settings
    settings = get_project_settings()
    settings.set('USER_AGENT', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    settings.set('CONCURRENT_REQUESTS', 5)
    settings.set('DOWNLOAD_DELAY', 1)
    settings.set('RETRY_TIMES', 5)
    settings.set('RETRY_HTTP_CODES', [403, 500, 502, 503, 504, 522, 524, 408, 429])
    settings.set('HTTPCACHE_ENABLED', False)
    settings.set('ROBOTSTXT_OBEY', False)
    
    process = CrawlerProcess(settings)
    process.crawl(PropertyProSpider)
    process.start()
    print("✅ Done scraping")