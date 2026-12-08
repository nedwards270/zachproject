import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException
from bs4 import BeautifulSoup
import pandas as pd
import time
import re

###THE ABOVE IS SET UP FOR WHAT I WAS USING IN AN OLD PROJECT. THE INITIAL PROJECT WAS MEANT TO SEARCH THE LIBRARY OF CONGRESS CATALOG FOR EVERYTHING RELEVANT TO THE 13TH AMENDMENT/THE CONFEDERACY. 
# I DECIDED TO USE HTML TO PARSE AND FIND THE SEARCH ENGINE, GENERATE A SEARCH AND THEN COPY ALL OF THE RELEVANT RESULTS INTO AN EXCEL SHEET. 
# I DELETED ALL OF THE EXCEL SHEET MUMBO BECAUSE I DON'T THINK YOU NEED THAT

### MAY BE USEFUL TO CREATE A DO NOT PASS
do_not_pass = ['Refine Your Search', 'Prev', 'Next', 'Legal',
               'Inspector General', 'USA.gov', 'External Link Disclaimer',
               'Feedback', 'Accessibility', 'Speech Enabled', 'Ask a Librarian',
               'Search/Browse Help', 'Search_Browse_Help']


### THIS IS THE SET UP FOR SELENIUM--IT WILL OPEN CHROME FOR YOU
def setup_webdriver(chrome_driver_path, wait_time=20):
    os.environ['PATH'] = f'{os.environ["PATH"]}:{os.path.dirname(chrome_driver_path)}'
    chrome_options = webdriver.ChromeOptions()
    driver = webdriver.Chrome(options=chrome_options)
    driver.implicitly_wait(wait_time)
    return driver

### THIS FUNCTION PERFORMS THE "SEARCH". WILL NEED TO CHANGE THE URL AND ADD INFO TO ADD IN THE USERNAME AND PASSWORD
def perform_search(driver, search_term, wait_time=20):
    URL = 'https://catalog.loc.gov/vwebv/searchBrowse'
    driver.get(URL)
    ###SINCE THE GOVT WEBSITE THOUGHT I WAS A BOT, I ADDED WAIT TIME
    dropdown = WebDriverWait(driver, wait_time).until(
        EC.presence_of_element_located((By.ID, "search-code")))
    dropdown.click()
    ### THIS IS THE IMPORTANT PART: FINDING WHERE TO DO THE SEARCH
    driver.find_element(By.XPATH, "//select[@id='search-code']/option[@value='SUBJ+']").click()

    search_box = WebDriverWait(driver, wait_time).until(
        EC.presence_of_element_located((By.ID, "search-argument")))
    ### THIS IS ACTUALLY DOING THE SEARCH
    search_box.send_keys(search_term)
    search_box.send_keys(Keys.RETURN)

    return driver

### WILL NEED TO CREATE YOUR OWN DRIVER PATH--YOU CAN SEE THIS IS FROM MY OLD COMPUTER
### THIS SECTION IS ALSO SETTING UP WHAT URL IT IS AND WHAT NEEDS TO BE ENTERED. IF USERNAME/PASSWORD, MAY NEED TWO VARIABLES OR A DICT
chrome_driver_path = '/simoneedwards/Downloads/chromedriver-mac-arm64/chromedriver'
initial_url = 'https://catalog.loc.gov/vwebv/searchBrowse'
search_term = 'Confederate States of America--Bibliography.'

driver = setup_webdriver(chrome_driver_path, wait_time=40)

### INCLUDED THESE IN CASE IT FAILS AND TO ADD MORE TIME
try:
    driver = perform_search(driver, search_term, wait_time=30)
except Exception as e:
    print(f"Oops. Try again. Error: {e}")
    driver.refresh()
    time.sleep(12)
    try:
        driver = perform_search(driver, search_term, wait_time=30)
    except TimeoutException as e:
        print(f"Still no :( {e}")

try:
    search_links = extract_search_links(driver)
except TimeoutException as e:
    print(f"Sad error: {e}")
except Exception as e:
    print(f"Ugh, another error: {e}")

### DELETED THE REST OF THE CODE THAT SNATCHED LINKS, CLEANED THEM, FOUND TITLES AND PUT THEM IN THE APPRORPRIATE DATA FRAMES FOR THE EXCEL SHEET. 
### YOU WILL PROBABLY NEED CODE FOR GRABBING AND DOWNLOADING LINKS. MY FIRST ASSESSMENT WOULD BE USING BEAUTIFUL SOUP TO PARSE HTML AND THEN DOWNLOAD.
###could write something like below, using beautiful soup, and would need to make sure what is being found is correct:
for link in soup.find_all("a", href=True):
    href = link["href"]
    if href.lower().endswith(".pdf"):
        ###Convert relative links (e.g., "/files/doc.pdf") to full URLs
        full_url = urljoin(page_url, href)
        file_name = os.path.basename(full_url)
        file_path = os.path.join(output_dir, file_name)

        print(f"Downloading {file_name}...")

        ### THIS LINE GETS THE ACTUAL LINKS AFTER THE FULL URL IS CONSTRUCTED
        pdf_response = requests.get(full_url)

        ###IF THE HTTP CODE IS OK, THIS OVERWRITES A FILE AT THE LOCATION (WILL NEED TO CHANGE FILE_PATH) AND THEN WRITE BINARY INTO NEW FILE
        if pdf_response.status_code == 200:
            with open(file_path, "wb") as f:
                f.write(pdf_response.content)
        else:
            print(f"Failed to download {full_url}")

print("Done!")


driver.quit()