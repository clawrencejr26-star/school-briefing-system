def parse_emails(email_list):
    """
    Takes raw email data and returns a structured list of important updates.
    Filters for keywords like 'assignment', 'due', 'grade', 'announcement'.
    """
    important_emails = []
    keywords = ["assignment", "due", "grade", "announcement", "quiz", "test", "exam", "homework"]

    import re

    for email in email_list:
        subject = email.get("subject", "").lower()
        snippet = email.get("snippet", "") 
        
        # Clean up the snippet (remove notification boilerplate)
        clean_snippet = re.sub(r'Notification settings\s*<.*?>', '', snippet, flags=re.DOTALL)
        clean_snippet = re.sub(r'Grade 1C \(2025-26\)\s*<.*?>', '', clean_snippet, flags=re.DOTALL)
        clean_snippet = re.sub(r'New announcement', '', clean_snippet, flags=re.IGNORECASE).strip()
        
        # Simple keyword matching
        if any(kw in subject for kw in keywords) or any(kw in snippet.lower() for kw in keywords):
            important_emails.append({
                "type": "EMAIL",
                "source": email.get("from"),
                "headline": email.get("subject"),
                "details": clean_snippet,
                "date": email.get("date"),
                "link": f"https://mail.google.com/mail/u/0/#inbox/{email.get('id')}"
            })
    
    return important_emails


def parse_classroom(course_list):
    """
    Takes raw classroom data and extracts upcoming deadlines.
    """
    deadlines = []
    
    for course in course_list:
        course_name = course.get("name", "Unknown Course")
        
        for work in course.get("latest_work", []):
            deadlines.append({
                "type": "CLASSROOM",
                "course": course_name,
                "task": work.get("title"),
                "due_date": work.get("due"),
                "details": work.get("description", "")[:100]
            })
            
    return deadlines
