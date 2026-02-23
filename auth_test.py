"""
auth_test.py - Tests Gmail and Google Classroom OAuth authentication.
Fetches the last 3 emails, the first 3 active Classroom courses, and
each course's latest coursework.
Run this once to generate token.json for future use.
"""

import os
import base64
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

import sys

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/classroom.courses.readonly",
    "https://www.googleapis.com/auth/classroom.student-submissions.me.readonly",
    "https://www.googleapis.com/auth/classroom.student-submissions.students.readonly",
    "https://www.googleapis.com/auth/classroom.coursework.me.readonly",
    "https://www.googleapis.com/auth/classroom.coursework.students.readonly",
]
CREDENTIALS_FILE = "credentials.json"
TOKEN_FILE = "token.json"


def get_credentials():
    creds = None

    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE, SCOPES
            )
            flow.redirect_uri = 'urn:ietf:wg:oauth:2.0:oob'
            auth_url, _ = flow.authorization_url(prompt='consent')

            # Check if code is provided via CLI argument
            if len(sys.argv) > 1:
                code = sys.argv[1]
                print(f"Using provided authorization code...")
                # Allow scope mismatch (happens with unverified apps)
                os.environ['OAUTHLIB_RELAX_TOKEN_SCOPE'] = '1'
                flow.fetch_token(code=code)
                creds = flow.credentials
            else:
                print('Please go to this URL: {}'.format(auth_url))
                print('\nRun this script again with the code as an argument:')
                print('python3 auth_test.py "YOUR_CODE_HERE"')
                sys.exit(0)

        with open(TOKEN_FILE, "w") as f:
            f.write(creds.to_json())
        print(f"Credentials saved to {TOKEN_FILE}")

    return creds


def get_email_body(payload):
    """Extract plain text body from a message payload."""
    if payload.get("mimeType") == "text/plain":
        data = payload.get("body", {}).get("data", "")
        if data:
            return base64.urlsafe_b64decode(data).decode("utf-8", errors="replace")

    for part in payload.get("parts", []):
        result = get_email_body(part)
        if result:
            return result

    return "(no text body)"


def main():
    print("Authenticating...")
    creds = get_credentials()
    print("Authenticated successfully!\n")

    # --- Gmail ---
    print("=" * 50)
    print("GMAIL — last 3 emails")
    print("=" * 50)
    gmail = build("gmail", "v1", credentials=creds)
    results = gmail.users().messages().list(userId="me", maxResults=3).execute()
    messages = results.get("messages", [])

    if not messages:
        print("No messages found.")
    else:
        for i, msg_ref in enumerate(messages, 1):
            msg = gmail.users().messages().get(
                userId="me", id=msg_ref["id"], format="full"
            ).execute()

            headers = {h["name"]: h["value"] for h in msg["payload"]["headers"]}
            subject = headers.get("Subject", "(no subject)")
            sender = headers.get("From", "(unknown sender)")
            date = headers.get("Date", "(unknown date)")
            body = get_email_body(msg["payload"])

            print(f"\nEmail #{i}")
            print(f"  From:    {sender}")
            print(f"  Date:    {date}")
            print(f"  Subject: {subject}")
            print(f"  Body preview: {body[:200].strip()}...")
            print("-" * 50)

    # --- Google Classroom ---
    print("\n" + "=" * 50)
    print("GOOGLE CLASSROOM — first 3 active courses")
    print("=" * 50)
    classroom = build("classroom", "v1", credentials=creds)
    courses_result = classroom.courses().list(
        courseStates=["ACTIVE"], pageSize=3
    ).execute()
    courses = courses_result.get("courses", [])

    if not courses:
        print("No active courses found.")
    else:
        for course in courses:
            course_id = course["id"]
            print(f"\nCourse: {course.get('name', '(unnamed)')}")
            print(f"  Section: {course.get('section', 'N/A')}")
            print(f"  Room:    {course.get('room', 'N/A')}")

            # Fetch latest coursework for this course
            cw_result = classroom.courses().courseWork().list(
                courseId=course_id,
                orderBy="updateTime desc",
                pageSize=1,
            ).execute()
            coursework_items = cw_result.get("courseWork", [])

            if not coursework_items:
                print("  Latest coursework: (none)")
            else:
                cw = coursework_items[0]
                print(f"  Latest coursework: {cw.get('title', '(untitled)')}")
                print(f"    Type:    {cw.get('workType', 'N/A')}")
                due = cw.get("dueDate")
                if due:
                    print(f"    Due:     {due.get('year')}-{due.get('month'):02d}-{due.get('day'):02d}")
                else:
                    print(f"    Due:     N/A")
            print("-" * 50)


if __name__ == "__main__":
    main()
