# 1. Import undetected_chromedriver instead of selenium's webdriver
import undetected_chromedriver as uc
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
from database import JobDatabase
import random
import re

# --------------------------
# CONFIG
# --------------------------
keyword = "Python"
location = "India"
max_pages = 10

# --------------------------
# INIT UNDETECTED DRIVER
# --------------------------
# 2. Initialize the undetected driver. It manages the driver executable automatically.
#    'use_subprocess=True' is recommended for stability.
print("Initializing undetected-chromedriver...")
options = uc.ChromeOptions()
options.add_argument("--start-maximized")  # maximize window
# options.user_data_dir = "your_chrome_profile_path"  # optional: reuse profile to reduce CAPTCHA

driver = uc.Chrome(options=options)  # <-- directly uc.Chrome, no Service needed

# --------------------------
# SCRAPING
# --------------------------
job_list = []

# Open Indeed homepage
driver.get("https://in.indeed.com/")

# --- Wait for search boxes to be ready ---
wait = WebDriverWait(driver, 20) # Increased wait time just in case
what_box = wait.until(EC.presence_of_element_located((By.ID, "text-input-what")))
where_box = driver.find_element(By.ID, "text-input-where")

# --- Enter search keyword and location ---
what_box.send_keys(keyword)
where_box.send_keys(Keys.CONTROL + "a")
where_box.send_keys(Keys.DELETE)
time.sleep(1)
where_box.send_keys(location)
where_box.send_keys(Keys.RETURN)
# time.sleep(random.uniform(2, 2.5))
current_page = 1
while current_page <= max_pages:
    print(f"\nScraping page {current_page}...")

    # Wait for the main job results container to load
    wait.until(EC.presence_of_element_located((By.ID, "mosaic-jobResults")))
    
    # Scroll to bottom to load all jobs dynamically
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)

    job_cards = driver.find_elements(By.CLASS_NAME, "job_seen_beacon")
    
    for card in job_cards:
        try:
            title = card.find_element(By.CSS_SELECTOR, "h2.jobTitle > a > span").text
        except:
            title = "N/A"
        try:
            # company = card.find_element(By.XPATH, '//*[@id="mosaic-provider-jobcards"]/ul/li[3]/div/div/div/div[1]/div/div/table/tbody/tr/td/div[2]/div/div[1]').text
            company = card.find_element(By.CSS_SELECTOR, '#mosaic-provider-jobcards > ul > li:nth-child(3) > div > div > div > div.slider_item.css-17bghu4.eu4oa1w0 > div > div > table > tbody > tr > td > div.company_location.css-i375s1.e37uo190 > div > div.css-1afmp4o.e37uo190').text

        except:
            company = "N/A"
        try:
            loc_text = card.find_element(By.XPATH, '//*[@id="mosaic-provider-jobcards"]/ul/li[2]/div/div/div/div[1]/div/div/table/tbody/tr/td/div[2]/div/div[2]').text
        except:
            loc_text = "N/A"
        # time.sleep(random.uniform(1, 0.5))
      

        try:
            salary = card.find_element(
                By.CSS_SELECTOR,
                '#mosaic-provider-jobcards > ul > li:nth-child(3) > div > div > div > div.slider_item.css-17bghu4.eu4oa1w0 > div > div > table > tbody > tr > td > div.jobMetaDataGroup.css-qspwa8.eu4oa1w0 > ul'
            ).text

            # Extract only the last number
            numbers = re.findall(r'\d+', salary.replace(',', ''))  # remove commas
            if numbers:
                salary = numbers[-1]  # keep last numeric part as string
            else:
                salary = "Not mentioned"

        except:
            salary = "Not mentioned"

        try:
            job_url = card.find_element(By.CSS_SELECTOR, "h2.jobTitle > a").get_attribute("href")
        except:
            job_url = ""

        job_list.append({
            "Job Title": title,
            "Company": company,
            "Location": loc_text,
            "Salary": salary,
            "Job URL": job_url
        })

    print(f"Scraped {len(job_cards)} jobs from this page. Total jobs: {len(job_list)}")
    
    # --- Check for and close any pop-ups ---
    try:
        close_button = driver.find_element(By.CSS_SELECTOR, "button.css-yi9ndv.e8ju0x51")
        close_button.click()
        # time.sleep(random.uniform(3,2))
        print("Closed a pop-up window.")
    except NoSuchElementException:
        pass

    # --- Pagination logic ---
    try:
        next_button = wait.until(EC.element_to_be_clickable((By.XPATH, '//a[@data-testid="pagination-page-next"]')))
        driver.execute_script("arguments[0].click();", next_button)
        current_page += 1
        # time.sleep(random.uniform(1,1.5))
    except TimeoutException:
        print("No more pages found or 'Next' button is not clickable.")
        break
    except Exception as e:
        print(f"An error occurred during pagination: {e}")
        break

driver.quit()

print(f"\n--- Scraping Finished ---")
print(f"Total jobs scraped: {len(job_list)}")
for job in job_list[:5]:
    print(job)



# Initialize DB handler
db = JobDatabase()
# Create table
db.create_table()
# Insert scraped jobs
db.insert_jobs(job_list)
# Export all jobs to Excel
db.export_to_excel("SELECT * FROM jobs", "all_jobs.xlsx")
# Export jobs with salary
# db.export_to_excel("SELECT * FROM jobs WHERE salary != 'Not mentioned'", "jobs_with_salary.xlsx")
# Close DB connection
db.close()    