import re
import requests
import streamlit as st
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import phonenumbers

# --------------------
# Helper Functions
# --------------------
def extract_email(text):
    email_regex = r"[\w\.-]+@[\w\.-]+"
    return re.findall(email_regex, text)

def extract_phone(text):
    phones = []
    for match in phonenumbers.PhoneNumberMatcher(text, "IN"):
        phones.append(phonenumbers.format_number(match.number, phonenumbers.PhoneNumberFormat.INTERNATIONAL))
    return phones

def extract_name_and_designation(text):
    lines = text.split("\n")
    lines = [line.strip() for line in lines if line.strip()]
    if lines:
        name = lines[0]
        designation = lines[1] if len(lines) > 1 else ""
        return name, designation
    return "", ""

def extract_location(text):
    locations = []
    for line in text.split("\n"):
        if any(keyword in line.lower() for keyword in ["india", "delhi", "gurgaon", "bangalore", "mumbai"]):
            locations.append(line.strip())
    return locations[0] if locations else ""


def scrape_linkedin_public_bio(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/89.0.4389.82 Safari/537.36"
    }
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, "html.parser")
            text_content = soup.get_text(separator="\n")
            return text_content
        else:
            return ""
    except Exception as e:
        return ""

# --------------------
# Streamlit App
# --------------------
st.set_page_config(page_title="LinkedIn Bio Extractor", layout="centered")
st.title("🔍 LinkedIn Bio Data Extractor")

url = st.text_input("Enter public LinkedIn profile URL:")

if url:
    st.info("Fetching and processing bio data...")
    bio_text = scrape_linkedin_public_bio(url)

    if bio_text:
        name, designation = extract_name_and_designation(bio_text)
        email = extract_email(bio_text)
        phone = extract_phone(bio_text)
        location = extract_location(bio_text)

        st.subheader("Extracted Information:")
        st.write(f"**Name:** {name}")
        st.write(f"**Designation:** {designation}")
        st.write(f"**Email(s):** {', '.join(email) if email else 'N/A'}")
        st.write(f"**Phone(s):** {', '.join(phone) if phone else 'N/A'}")
        st.write(f"**Location:** {location if location else 'N/A'}")
    else:
        st.error("Failed to fetch or parse LinkedIn bio. Make sure it's a public profile.")
