import time
import datetime
import sqlite3
import random
from playwright.sync_api import sync_playwright
from parser import parse_detail

BASE_URL = "https://www.chinadrugtrials.org.cn"
SEARCH_LIST_URL = f"{BASE_URL}/clinicaltrials.searchlist.dhtml"

def get_db_connection():
    conn = sqlite3.connect('clinical_trials.db')
    conn.row_factory = sqlite3.Row
    return conn

def scrape_trials(max_pages=1):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            viewport={'width': 1280, 'height': 800}
        )
        page = context.new_page()
        page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

        try:
            print(f"[{datetime.datetime.now()}] Accessing search list...")
            page.goto(SEARCH_LIST_URL, wait_until="load", timeout=60000)

            # Wait for content to render
            found = False
            for _ in range(30):
                time.sleep(2)
                if "登记号" in page.content():
                    found = True
                    break

            if not found:
                print("Failed to load search list.")
                return

            all_new_trials = []

            for current_page in range(1, max_pages + 1):
                print(f"Scraping page {current_page}...")

                # Get all registration links on the current page
                # They are links that contain 'CTR' text
                links = page.locator("a:has-text('CTR')").all()
                print(f"Found {len(links)} trials on page {current_page}")

                trial_ids_on_page = []
                for link in links:
                    reg_id = link.inner_text().strip()
                    trial_ids_on_page.append((reg_id, link))

                for reg_id, link in trial_ids_on_page:
                    # Check if we already have this trial and if its status changed
                    # For simplicity, we crawl all on the first page to check for updates

                    print(f"  Fetching details for {reg_id}...")
                    try:
                        with context.expect_page() as new_page_info:
                            link.click()

                        detail_page = new_page_info.value
                        detail_page.wait_for_load_state("networkidle")

                        # Wait for detail content
                        detail_found = False
                        for _ in range(10):
                            if "试验专业题目" in detail_page.content():
                                detail_found = True
                                break
                            time.sleep(1)

                        if detail_found:
                            trial_data = parse_detail(detail_page.content())
                            save_trial(trial_data)
                            all_new_trials.append(trial_data)
                        else:
                            print(f"    Failed to load detail for {reg_id}")

                        detail_page.close()
                    except Exception as e:
                        print(f"    Error fetching {reg_id}: {e}")

                    time.sleep(random.uniform(1, 3)) # Human-like delay

                # Pagination logic
                if current_page < max_pages:
                    next_btn = page.locator("a:has-text('下一页')")
                    if next_btn.is_visible():
                        next_btn.click()
                        time.sleep(5)
                    else:
                        break

            return all_new_trials

        except Exception as e:
            print(f"Scraper error: {e}")
        finally:
            browser.close()

def save_trial(data):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if exists
    cursor.execute("SELECT trial_status FROM trials WHERE registration_id = ?", (data['registration_id'],))
    row = cursor.fetchone()

    if row:
        # Update existing
        old_status = row['trial_status']
        if old_status != data['trial_status']:
            print(f"    Status changed: {old_status} -> {data['trial_status']}")

        columns = ', '.join([f"{k} = ?" for k in data.keys()])
        values = list(data.values())
        values.append(data['registration_id'])
        cursor.execute(f"UPDATE trials SET {columns} WHERE registration_id = ?", values)
    else:
        # Insert new
        print(f"    New trial found: {data['registration_id']}")
        data['is_new'] = 1
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['?' for _ in data])
        cursor.execute(f"INSERT INTO trials ({columns}) VALUES ({placeholders})", list(data.values()))

    conn.commit()
    conn.close()

if __name__ == "__main__":
    scrape_trials(max_pages=1)
