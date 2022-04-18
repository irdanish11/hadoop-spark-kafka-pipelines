from __future__ import annotations
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.wait import WebDriverWait
from bs4 import BeautifulSoup
from typing import Dict, List, Tuple
from time import sleep
from tqdm import tqdm
import pandas as pd
import requests
import re


def get_page_houses(page_url: str, base_url) -> Tuple[List[str], str]:
    result = requests.get(page_url)
    soup = BeautifulSoup(result.text, "html.parser")
    # articles = soup.find_all('article', class_='f0349ab4')
    links = soup.find_all('a', class_='_7ac32433')
    urls = [base_url + link['href'] for link in links if link.has_attr('href')]
    try:
        next_page = soup.find('a', title='Next', class_='b7880daf')['href']
    except TypeError:
        next_page = None
    return urls, next_page


def get_houses_urls(url: str, base_url: str, delay: int) -> List[str]:
    print('Getting property URLs...')
    houses_urls = []
    page_houses, next_page = get_page_houses(url, base_url)
    houses_urls.extend(page_houses)
    i = 1
    while True:
        sleep(delay)
        print(f"Page {i}")
        if next_page is None:
            break
        url = f"{BASE_URL}{next_page}"
        page_houses, next_page = get_page_houses(url, BASE_URL)
        houses_urls.extend(page_houses)
        i += 1
    print('Properties URL scraping finished!')
    print(f"Total properties found: {len(houses_urls)}\n\n")
    return houses_urls


def get_driver(window_size: str = '1920,1080') -> webdriver.Chrome:
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument(f"--window-size={window_size}")
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('disable-notifications')
    chrome_options.add_argument('--disable-infobars')
    chrome_options.add_argument("disable-infobars")
    chrome_options.add_argument('start-maximized')
    # Pass the argument 1 to allow and 2 to block
    chrome_options.add_experimental_option("prefs", {
        "profile.default_content_setting_values.notifications": 2
    })
    driver = webdriver.Chrome(options=chrome_options)
    return driver


def get_soup(browser: webdriver.Chrome, url: str, verbose: bool = True
             ) -> BeautifulSoup:
    if verbose:
        print('\n\nGetting URL...')
    browser.get(url)
    script = "return document.getElementsByTagName('html')[0].innerHTML"
    soup = ''
    try:
        # browser.find_element(by=By.XPATH,
        # value="// div[contains(text(),\'Price/sq. ft.')]").click()
        # print('Web driver wait...')
        WebDriverWait(browser, 5)
        if verbose:
            print("Executing script...")
        html = browser.execute_script(script)
        soup = BeautifulSoup(html, "html.parser")
    except TimeoutException:
        print("Loading took too much time!-Try again")
    # close the automated browser
    browser.close()
    return soup


def find_in_amenities(html_text: str, soup: BeautifulSoup) -> str:
    try:
        rooms = soup.find_all('span', class_='_17984a2c')
        for r in rooms:
            if html_text in r.text:
                feature = re.sub(r'\D', '', r.text)
                if feature == '':
                    feature = '0'
                return feature
    except AttributeError:
        return '0'
    return '0'


def company_features(soup: BeautifulSoup) -> Dict[str, str]:
    company = {}
    new_soup = soup.find('div', class_='b4a325e6')
    try:
        company['company'] = soup.find('div', class_='_5a588edf').text
    except AttributeError:
        company['company'] = ''
    try:
        company['company_status'] = new_soup.find(
            'span', class_='_6a016d4e').text
    except AttributeError:
        company['company_status'] = ''
    return company


def price_features(soup: BeautifulSoup) -> Dict[str, float | int]:
    price = {}
    price_change = soup.find('div', class_='_248999bf').text.split()[-1]
    price['percent_change'] = float(re.sub(r'[^\d.]', '', price_change))

    change = soup.find_all('span', class_='_71bbbd7b')
    price['six_month'] = int(re.sub(r'\D', '', change[0].text))
    price['twelve_month'] = int(re.sub(r'\D', '', change[1].text))
    price['twentyfour_month'] = int(re.sub(r'\D', '', change[2].text))
    return price


def doc_features(soup: BeautifulSoup, verbose: bool = True
                 ) -> Dict[str, str | int | float]:
    if verbose:
        print('Extracting features from HTML...\n')
    features = {}
    # finding details
    details = soup.find_all('span', class_='_812aa185')
    for d in details:
        features[d['aria-label']] = d.text
    # finding bathrooms if not found above
    if 'Baths' not in features.keys() or features['Baths'] == '-':
        features['Baths'] = find_in_amenities('Bathrooms', soup)
    if 'Beds' not in features.keys() or features['Beds'] == '-':
        features['Beds'] = find_in_amenities('Bedrooms', soup)
    features['Baths'] = int(features['Baths'])
    features['Beds'] = int(features['Beds'])
    features['Area'] = float(re.sub(r'[^\d.]', '', features['Area']))
    # price normalization
    unit = features['Price'].split()[-1]
    number = float(re.sub(r'[^\d.]', '', features['Price']))
    if unit == 'Crore':
        features['Price'] = int(number * 10000000)
    elif unit == 'Lakh':
        features['Price'] = int(number * 100000)
    elif unit == 'Arab':
        features['Price'] = int(number * 1000000000)

    amenities = soup.find_all('li', class_='_579bdb8a')
    features['number_amenities'] = len(amenities)
    # area index
    area_index = soup.find_all('h2')[-2].text.split(',')[-1]
    try:
        features['area_index'] = int(re.sub(r'\D', '', area_index))
    except ValueError:
        features['area_index'] = int(features['Area'])
    # price index features and company features
    features.update(price_features(soup))
    features.update(company_features(soup))
    features['description'] = soup.find('span', class_='_2a806e1e').text
    return features


def date_time(dt: str) -> str:
    dt = dt.split()
    num, unit = int(dt[0]), dt[1]
    if unit == 'hour' or unit == 'hours':
        date = datetime.now() - timedelta(hours=num)
    elif unit == 'days' or unit == 'day':
        date = datetime.now() - timedelta(days=num)
    elif unit == 'week' or unit == 'weeks':
        date = datetime.now() - timedelta(weeks=num)
    elif unit == 'months' or unit == 'month':
        date = datetime.now() - timedelta(days=num*30)
    elif unit == 'years' or unit == 'year':
        date = datetime.now() - timedelta(days=num*365)
    else:
        date = datetime.now()
    return date.strftime('%Y-%m-%d %H:%M:%S')


def main(base_url: str, start_url: str, delay: int, verbose: bool) -> None:
    property_urls = get_houses_urls(start_url, base_url, delay=1)
    features_list = []
    # scraping data from each property
    for url in tqdm(property_urls):
        soup = get_soup(get_driver(), url, verbose=verbose)
        features_list.append(doc_features(soup, verbose=verbose))
        sleep(delay)
    # saving data to csv
    df = pd.DataFrame(features_list)
    df['Creation date'] = df['Creation date'].apply(date_time)
    df.rename(columns={'Creation date': 'creation_date', 'Type': 'type',
                       'Price': 'price', 'Location': 'location',
                       'Baths': 'baths', 'Area': 'area',
                       'Purpose': 'purpose', 'Beds': 'beds'}, inplace=True)
    df.to_csv('data.csv', index_label='property_id')
    print('Data scraping completed successfully and data saved to data.csv!')


if __name__ == '__main__':
    BASE_URL = 'https://www.zameen.com'
    START_URL = f"{BASE_URL}/Houses_Property/Islamabad_F_7-165-1.html"
    main(BASE_URL, START_URL, delay=1, verbose=False)
