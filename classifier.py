from replies import *

def get_reply(message):

    message = message.lower()

    if any(word in message for word in
           ["price", "pricing", "cost", "quotation", "quote"]):
        return pricing_reply

    elif any(word in message for word in
             ["demo", "meeting", "appointment", "schedule"]):
        return demo_reply

    elif any(word in message for word in
             ["support", "help", "issue", "error", "problem"]):
        return support_reply

    elif any(word in message for word in
             ["complaint", "bad", "unhappy", "poor"]):
        return complaint_reply

    elif any(word in message for word in
             ["job", "career", "internship", "resume"]):
        return career_reply

    else:
        return general_reply