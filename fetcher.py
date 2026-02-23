import os.path
import base64
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# If modifying these scopes, delete the file token.json.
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
            raise Exception("No valid token.json found. Please run auth_test.py first.")
    return creds


def get_gmail_service():
    creds = get_credentials()
    return build("gmail", "v1", credentials=creds)


def get_classroom_service():
    creds = get_credentials()
    return build("classroom", "v1", credentials=creds)


def fetch_emails(limit=5):
    service = get_gmail_service()
    results = service.users().messages().list(userId="me", maxResults=limit).execute()
    messages = results.get("messages", [])
    email_data = []

    if not messages:
        return []

    for msg in messages:
        full_msg = service.users().messages().get(userId="me", id=msg["id"], format="full").execute()
        payload = full_msg.get("payload", {})
        headers = {h["name"]: h["value"] for h in payload.get("headers", [])}
        
        body = get_email_body(payload)
        
        # Use snippet if body is empty or too short, otherwise use first 500 chars of body
        content = body if len(body) > 10 else full_msg.get("snippet", "")
        
        email_data.append({
            "id": msg["id"],
            "snippet": content[:500],  # Increased limit from snippet default
            "subject": headers.get("Subject", "(no subject)"),
            "from": headers.get("From", "(unknown sender)"),
            "date": headers.get("Date", ""),
            "body": body
        })
    return email_data


def get_email_body(payload):
    if payload.get("mimeType") == "text/plain":
        data = payload.get("body", {}).get("data", "")
        if data:
            return base64.urlsafe_b64decode(data).decode("utf-8", errors="replace")
    
    parts = payload.get("parts", [])
    for part in parts:
        res = get_email_body(part)
        if res:
            return res
    return ""


def fetch_courses(limit=5):
    service = get_classroom_service()
    results = service.courses().list(courseStates=["ACTIVE"], pageSize=limit).execute()
    courses = results.get("courses", [])
    course_data = []

    if not courses:
        return []

    for course in courses:
        cw_result = service.courses().courseWork().list(
            courseId=course["id"], orderBy="updateTime desc", pageSize=3
        ).execute()
        
        work_items = cw_result.get("courseWork", [])
        clean_work = []
        for w in work_items:
            due = w.get("dueDate")
            due_str = f"{due['year']}-{due['month']:02d}-{due['day']:02d}" if due else "No due date"
            clean_work.append({
                "title": w.get("title"),
                "description": w.get("description"),
                "due": due_str,
                "type": w.get("workType")
            })

        course_data.append({
            "name": course.get("name"),
            "section": course.get("section"),
            "room": course.get("room"),
            "latest_work": clean_work
        })
    return course_data
