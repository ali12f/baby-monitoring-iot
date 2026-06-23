# actuators.py
# Simulates physical outputs in terminal
# When Pi is connected, replace print statements with GPIO commands

def set_led_color(level):
    """Prints the LED color status to terminal"""
    colors = {
        0: "🟢 LED: GREEN  — Baby is safe",
        1: "🟡 LED: YELLOW — Watch mode",
        2: "🔴 LED: RED    — Warning!",
        3: "🔴 LED: RED    — DANGER!"
    }
    print(f"  [LED] {colors.get(level, 'Unknown')}")

def set_buzzer(level):
    """Simulates buzzer in terminal"""
    if level == 3:
        print("  [BUZZER] 🔊 BUZZER ON — Emergency alarm!")
    else:
        print("  [BUZZER] 🔇 Buzzer OFF")

def update_status(level):
    """Updates both LED and buzzer based on alert level"""
    set_led_color(level)
    set_buzzer(level)