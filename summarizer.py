def summarize_briefing(emails, deadlines):
    """
    Creates a prioritized briefing using simple logic.
    Focuses on:
    1. Important Announcements (High Priority)
    2. Homework / To-Dos (Medium Priority)
    3. What Was Learned / Class Updates (Low Priority)
    """
    import re
    from datetime import datetime

    # Categorize items
    high_priority = []
    homework = []
    class_updates = []

    # Simple keyword-based classification
    for e in emails:
        text = (e['headline'] + " " + e['details']).lower()
        date_str = e.get('date', 'Unknown Date')
        
        # Try to parse date for cleaner display
        try:
            dt = datetime.strptime(date_str, "%a, %d %b %Y %H:%M:%S %z")
            clean_date = dt.strftime("%a, %b %d")
        except:
            clean_date = date_str[:16]  # Fallback

        item = {
            "text": f"**{clean_date}**: {e['headline']}\n   Details: {e['details']}\n   Source: {e['source']}",
            "raw": text
        }

        if any(w in text for w in ['exam', 'test', 'urgent', 'important', 'reminder', 'founder', 'holiday', 'trip', 'picnic']):
            high_priority.append(item)
        elif any(w in text for w in ['homework', 'due', 'complete', 'finish', 'worksheet', 'prepare']):
            homework.append(item)
        else:
            class_updates.append(item)

    # Build the briefing
    briefing = ""
    briefing += "==================================================\n"
    briefing += "📅 SCHOOL BRIEFING\n"
    briefing += "==================================================\n\n"

    if high_priority:
        briefing += "🚨 IMPORTANT ANNOUNCEMENTS:\n"
        for i in high_priority:
            briefing += f"{i['text']}\n\n"
    
    if homework:
        briefing += "📝 HOMEWORK & TO-DO:\n"
        for i in homework:
            briefing += f"{i['text']}\n\n"

    if deadlines:
        briefing += "⏳ UPCOMING DEADLINES:\n"
        for d in deadlines:
             briefing += f"- [ ] {d['course']}: {d['task']} (Due: {d['due_date']})\n"
        briefing += "\n"

    if class_updates:
        briefing += "📚 CLASS UPDATES (What was done today):\n"
        for i in class_updates:
            briefing += f"{i['text']}\n"
    
    briefing += "\n==================================================\n"
    
    return briefing
