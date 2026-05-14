import argparse
import datetime
import sys
from scraper import scrape_trials
from reporter import generate_daily_report

def main():
    parser = argparse.ArgumentParser(description="China Drug Trials Scraper & Reporter")
    parser.add_argument("--pages", type=int, default=1, help="Number of pages to scrape (default: 1)")
    parser.add_argument("--report-only", action="store_true", help="Only generate report without scraping")

    args = parser.parse_args()

    print(f"[{datetime.datetime.now()}] Starting pipeline...")

    if not args.report_only:
        print(f"Scraping {args.pages} page(s)...")
        new_trials = scrape_trials(max_pages=args.pages)
        if new_trials:
            print(f"Found {len(new_trials)} new/updated trials.")
        else:
            print("No new/updated trials found or error during scraping.")

    report_file = generate_daily_report()
    print(f"Pipeline finished. Report generated: {report_file}")

if __name__ == "__main__":
    main()
