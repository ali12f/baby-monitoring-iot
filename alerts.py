# alerts.py
# Sends Email + Telegram alerts to parents

import smtplib
import urllib.request
import urllib.parse
import json

# ── Email Settings ────────────────────────────────────────────
EMAIL_SENDER   = "ali222fouani@gmail.com"
EMAIL_PASSWORD = "djoa edkt dlwm eoli"
EMAIL_RECEIVER = "ali234fouani@gmail.com"

# ── Telegram Settings ─────────────────────────────────────────
TELEGRAM_TOKEN   = "8579070843:AAHkfJWxLSCNTgVgiVREuv0RpFSLt2u6PLE"
TELEGRAM_CHAT_ID = "1898296444"


# ─────────────────────────────────────────────────────────────

def send_email(subject, body):
    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        message = f"Subject: {subject}\n\n{body}"
        server.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, message)
        server.quit()
        print(f"  [EMAIL] Sent: {subject}")
    except Exception as e:
        print(f"  [EMAIL] Failed: {e}")


def send_telegram(message):
    """Sends a Telegram message. Free, unlimited, no extra libraries."""
    try:
        url  = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        data = urllib.parse.urlencode({
            "chat_id":    TELEGRAM_CHAT_ID,
            "text":       message,
            "parse_mode": "HTML"
        }).encode("utf-8")
        req      = urllib.request.Request(url, data=data)
        response = urllib.request.urlopen(req, timeout=10)
        result   = json.loads(response.read().decode())
        if result.get("ok"):
            print(f"  [TELEGRAM] Sent successfully!")
        else:
            print(f"  [TELEGRAM] API error: {result}")
    except Exception as e:
        print(f"  [TELEGRAM] Failed: {e}")


def trigger_alert(level, score, data):

    air = "Good" if data["air_quality"] == 0 else "Poor"

    if level == 1:
        print("  [ALERT] Level 1 - Dashboard warning only")

    elif level == 2:
        email_body = (
            f"BabyBreath Warning!\n\n"
            f"Health Score: {score}/100\n"
            f"Temperature: {data['temperature']}C\n"
            f"Humidity: {data['humidity']}%\n"
            f"Air Quality: {air}\n"
            f"Please check the baby."
        )
        telegram_msg = (
            f"⚠️ <b>BabyBreath WARNING</b>\n\n"
            f"🏥 Health Score: <b>{score}/100</b>\n"
            f"🌡 Temperature: {data['temperature']}°C\n"
            f"💧 Humidity: {data['humidity']}%\n"
            f"💨 Air Quality: {air}\n\n"
            f"👀 Please check the baby."
        )
        send_email("BabyBreath - Warning Alert", email_body)
        send_telegram(telegram_msg)

    elif level == 3:
        email_body = (
            f"CRITICAL EMERGENCY!\n\n"
            f"Health Score: {score}/100\n"
            f"Temperature: {data['temperature']}C\n"
            f"Humidity: {data['humidity']}%\n"
            f"No breathing movement detected!\n\n"
            f"CHECK THE BABY IMMEDIATELY!"
        )
        telegram_msg = (
            f"🚨 <b>EMERGENCY — BabyBreath DANGER!</b>\n\n"
            f"🏥 Health Score: <b>{score}/100</b>\n"
            f"🌡 Temperature: {data['temperature']}°C\n"
            f"💧 Humidity: {data['humidity']}%\n"
            f"😶 <b>NO BREATHING DETECTED!</b>\n\n"
            f"🆘 <b>CHECK THE BABY IMMEDIATELY!</b>"
        )
        send_email("BabyBreath - CRITICAL EMERGENCY", email_body)
        send_telegram(telegram_msg)


# ── Test — run:  python alerts.py ────────────────────────────
if __name__ == "__main__":
    print("Testing Telegram...")
    send_telegram(
        "🧪 <b>BabyBreath Test</b>\n\n"
        "✅ Telegram is connected and working!\n"
        "You will now receive all BabyBreath alerts here."
    )
    print("\nTesting Email...")
    send_email("BabyBreath Test", "This is a test email from BabyBreath system.")
    print("\nDone.")