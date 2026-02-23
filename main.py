import fetcher
import parser
import summarizer
import reporter

def main():
    print("Fetching data from Google APIs...")
    
    # 1. Fetch
    try:
        raw_emails = fetcher.fetch_emails(limit=10)
    except Exception as e:
        print(f"Error fetching emails: {e}")
        raw_emails = []

    try:
        raw_classroom = fetcher.fetch_courses(limit=5)
    except Exception as e:
        print(f"Error fetching classroom data: {e}")
        raw_classroom = []

    # 2. Parse
    important_emails = parser.parse_emails(raw_emails)
    deadlines = parser.parse_classroom(raw_classroom)

    # 3. Summarize
    briefing = summarizer.summarize_briefing(important_emails, deadlines)

    # 4. Report
    reporter.print_report(briefing)

if __name__ == "__main__":
    main()
