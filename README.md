# Vipto Nearby Seller Discovery & CRM Automation

Live Demo : https://vipto-seller-automation-1.onrender.com

A lightweight, $0-cost automation tool that discovers nearby local sellers from Google Maps by **locality** and **business category**, detects duplicates against existing CRM records, filters out listings with missing phone numbers, and exports a clean CSV formatted for Vipto CRM's built-in **CSV Import & Export Engine**.

## Features
- **Automated Google Maps Discovery:** Searches any locality and category using headless Playwright (Chromium).
- **Exact Vipto CRM Dropdowns:** Pre-loaded with Vipto CRM's exact categories (`Fashion`, `Footwear`, `Electronics`, `Mobile`, `Sports`, `Jewelry`, `Home & Living`, `Beauty & Personal Care`, `Groceries`, `Kitchen & Dining`, `Books & Stationery`, `Handicrafts`) and popular Pune/Bangalore localities (plus a custom locality option).
- **Exact CRM Field Extraction:** Collects:
  - `Store Name`
  - `Google Maps Link`
  - `WhatsApp/Phone Number`
  - `Category`
  - `Created By`
  - `Status` (default: `🔍 Sourced`)
- **Smart Duplicate Detection:** Compares normalized phone numbers (last 10 digits) and Google Maps URLs against either a local cache (`data/crm_records.csv`) or an uploaded CSV exported directly from `crm.vipto.in`.
- **Auto Validation Guard:** Automatically unchecks stores with missing phone numbers (`N/A` or blank) to prevent validation errors during CRM bulk import.
- **Interactive Dark-Theme Dashboard:** Built with Streamlit, featuring live metric cards (Total Discovered, Ready to Import, Duplicates Flagged, Missing Phone), clickable Google Maps links, and one-click CSV export.

## Tech Stack
- **Python 3.x**
- **Playwright (Chromium)** — Free automated Google Maps browsing & extraction
- **Streamlit** — Interactive web dashboard for interns
- **Pandas** — Data cleaning, deduplication, and CSV formatting

## Setup & Usage
1. Clone the repository:
   ```bash
   git clone [https://github.com/](https://github.com/)<hiteshpatil1709>/vipto-seller-automation.git
   cd vipto-seller-automation
