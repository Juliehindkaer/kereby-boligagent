import os
import requests
from bs4 import BeautifulSoup
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import time

# Din e-mail (afsender og modtager)
sender_email = "DIN_ADRESSE@outlook.com"
receiver_email = "julie_hindkaer@hotmail.com"
password = os.getenv("OUTLOOK_APP_PASSWORD")

# URL til Kerebys lejeboliger
URL = "https://kerebyudlejning.dk/lejeboliger"

# Gem tidligere fundne boliger
seen_listings = set()

def check_new_listings():
    response = requests.get(URL)
    soup = BeautifulSoup(response.text, "html.parser")

    # Eksempel: finder bolig-elementer (justér hvis HTML ændres)
    listings = soup.find_all("a", class_="property-card")

    new_listings = []
    for listing in listings:
        link = "https://kerebyudlejning.dk" + listing.get("href")
        title = listing.find("h3").get_text(strip=True)
        price = listing.find("div", class_="price").get_text(strip=True) if listing.find("div", class_="price") else "Ukendt pris"

        if link not in seen_listings:
            seen_listings.add(link)
            new_listings.append((title, price, link))

    if new_listings:
        send_email(new_listings)

def send_email(new_listings):
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"{len(new_listings)} ny(e) bolig(er) på Kereby"
    msg["From"] = sender_email
    msg["To"] = receiver_email

    body = ""
    for title, price, link in new_listings:
        body += f"{title}\nPris: {price}\nLink: {link}\n\n"

    msg.attach(MIMEText(body, "plain"))

    with smtplib.SMTP("smtp.office365.com", 587) as server:
        server.starttls()
        server.login(sender_email, password)
        server.sendmail(sender_email, receiver_email, msg.as_string())
        print("Mail sendt!")

# Kør hvert 10. minut
while True:
    check_new_listings()
    time.sleep(30)
  
