import requests
from bs4 import BeautifulSoup
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def formscraper(url):
    response = requests.get(url)
    soup = BeautifulSoup(response.content, 'html.parser')
    form = soup.find_all('form')
    for f in  form:
        inputs = f.find_all('input')
        for i in inputs:
            print(i.get('name'))


url = "https://0adf000904b71b2c80546cfa00260039.web-security-academy.net/login"
formscraper(url)
