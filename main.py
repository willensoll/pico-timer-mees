import time
import random
from picographics import PicoGraphics, DISPLAY_PICO_DISPLAY, PEN_RGB565
from pimoroni import RGBLED, Button
from battery import read_battery_voltage, battery_low

display = PicoGraphics(display=DISPLAY_PICO_DISPLAY, pen_type=PEN_RGB565, rotate=0)
display.set_backlight(0.8)

WIDTH, HEIGHT = display.get_bounds()

BLACK = display.create_pen(0, 0, 0)
WHITE = display.create_pen(255, 255, 255)
RED = display.create_pen(255, 0, 0)
BLUE = display.create_pen(0, 0, 255)
YELLOW = display.create_pen(255, 255, 0)
PINK = display.create_pen(255, 80, 180)
CYAN = display.create_pen(0, 255, 255)
MAGENTA = display.create_pen(255, 0, 255)
GREEN = display.create_pen(0, 255, 0)

led = RGBLED(6, 7, 8)
button_a = Button(12)
button_b = Button(13)
button_x = Button(14)
button_y = Button(15)

MODE_COUNTDOWN = 0
MODE_BREAKUP_DATE = 1
MODE_RELINQUISH_DATE = 2
MODE_FIREWORKS = 3
MODE_PARTICIPANT = 4
MODE_PROJECT = 5

mode = MODE_COUNTDOWN

TEST_MIDPOINT_NOW = False
TEST_END_FLAG_NOW = True

MIDPOINT_MESSAGE = 0
MIDPOINT_PROMPT = 1
MIDPOINT_REASSESS_ASK = 2
MIDPOINT_REASSESS_OPTIONS = 3
MIDPOINT_DONE = 4

midpoint_state = MIDPOINT_MESSAGE if TEST_MIDPOINT_NOW else MIDPOINT_DONE

continue_measurement = None
counting_up = False
screen_off = False
data_collection_complete = False
end_flag = False

if TEST_END_FLAG_NOW:
    end_flag = True
    midpoint_state = MIDPOINT_MESSAGE


def tuple_to_seconds(year, month, day):
    return time.mktime((year, month, day, 0, 0, 0, 0, 0))


def days_until_target(year, month, day):
    now = time.localtime()
    now_seconds = tuple_to_seconds(now[0], now[1], now[2])
    target_seconds = tuple_to_seconds(year, month, day)
    return int((target_seconds - now_seconds) // 86400)


def days_since_target(year, month, day):
    now = time.localtime()
    now_seconds = tuple_to_seconds(now[0], now[1], now[2])
    target_seconds = tuple_to_seconds(year, month, day)
    return int((now_seconds - target_seconds) // 86400)


def midpoint_reached():
    breakup_seconds = tuple_to_seconds(2024, 8, 13)
    midpoint_seconds = breakup_seconds + int(1525.7 * 86400)
    now = time.localtime()
    now_seconds = tuple_to_seconds(now[0], now[1], now[2])
    return now_seconds >= midpoint_seconds


def draw_countdown():
    display.set_pen(BLACK)
    display.clear()

    if counting_up:
        days_value = days_since_target(2024, 8, 13)
        label1 = "days since"
        label2 = "breakup"
    else:
        days_value = days_until_target(2032, 8, 12)
        label1 = "days until"
        label2 = "relinquishment"

    display.set_pen(WHITE)
    display.text(str(days_value), 10, 10, 240, 4)
    display.text(label1, 10, 60, 240, 3)
    display.text(label2, 10, 95, 240, 3)
    display.update()


def draw_breakup_date():
    display.set_pen(BLACK)
    display.clear()
    display.set_pen(WHITE)
    display.text("Relationship Termination date:", 10, 10, 220, 3)
    display.set_pen(RED)
    display.text("13-08-2024", 10, 90, 220, 3)
    display.update()


def draw_relinquishment_date():
    display.set_pen(BLACK)
    display.clear()
    display.set_pen(WHITE)
    display.text("Attachment Bond", 10, 10, 220, 3)
    display.text("Relinquishment date:", 10, 58, 220, 3)
    display.set_pen(RED)
    display.text("12-08-2032", 10, 100, 220, 3)
    display.update()


def draw_participant():
    display.set_pen(BLACK)
    display.clear()
    display.set_pen(WHITE)
    display.text("Participant number 321", 10, 40, 240, 3)
    display.update()


def draw_project():
    display.set_pen(BLACK)
    display.clear()
    display.set_pen(WHITE)
    display.text("Project 4.18", 10, 45, 240, 3)
    display.update()


def draw_firework_frame():
    display.set_pen(BLACK)
    display.clear()

    cx = random.randint(40, 200)
    cy = random.randint(25, 90)

    colours = [RED, BLUE, YELLOW, PINK, CYAN, WHITE]
    colour = random.choice(colours)

    display.set_pen(colour)
    display.circle(cx, cy, 3)

    offsets = [
        (0, -20), (0, 20), (-20, 0), (20, 0),
        (-14, -14), (14, -14), (-14, 14), (14, 14),
        (-8, -20), (8, -20), (-8, 20), (8, 20)
    ]

    for dx, dy in offsets:
        display.circle(cx + dx, cy + dy, 2)

    display.set_pen(WHITE)
    display.text("*", cx - 3, cy - 3, WIDTH, 2)
    display.update()


def draw_data_complete():
    display.set_pen(BLACK)
    display.clear()
    display.set_pen(WHITE)
    display.text("Data collection", 10, 30, 240, 3)
    display.text("complete.", 10, 70, 240, 3)
    display.text("press any button", 10, 118, 240, 2)
    display.update()


def draw_attachment_prompt():
    display.set_pen(BLACK)
    display.clear()
    display.set_pen(WHITE)
    display.text("Attachment bond", 10, 20, 240, 3)
    display.text("relinquished?", 10, 65, 240, 3)
    display.text("A = yes", 10, 95, 240, 2)
    display.text("X = no", 10, 115, 240, 2)
    display.update()


def draw_hypothesis_confirmed():
    display.set_pen(BLACK)
    display.clear()
    display.set_pen(GREEN)
    display.text("hypothesis", 10, 35, 240, 3)
    display.text("confirmed.", 10, 75, 240, 3)
    display.update()


def draw_hypothesis_falsified():
    display.set_pen(BLACK)
    display.clear()
    display.set_pen(RED)
    display.text("hypothesis", 10, 35, 240, 3)
    display.text("falsified.", 10, 75, 240, 3)
    display.update()


def draw_data_reassessed_ask():
    display.set_pen(BLACK)
    display.clear()
    display.set_pen(WHITE)
    display.text("Data", 10, 25, 240, 3)
    display.text("reassesed?", 10, 65, 240, 3)
    display.text("A = yes", 10, 115, 240, 2)
    display.update()


def draw_reassess_options():
    display.set_pen(BLACK)
    display.clear()
    display.set_pen(WHITE)
    display.text("A) Replicate", 10, 16, 240, 2)
    display.text("measurement?", 10, 36, 240, 2)
    display.text("B) Continue measurement?", 10, 68, 240, 2)
    display.text("Y) Stop data collection?", 10, 100, 240, 2)
    display.update()


def draw_low_battery():
    display.set_pen(BLACK)
    display.clear()
    display.set_pen(RED)
    display.text("Low battery", 10, 35, 240, 4)
    display.text("please charge", 10, 80, 240, 3)
    display.update()


def turn_screen_off():
    display.set_pen(BLACK)
    display.clear()
    display.update()
    display.set_backlight(0.0)
    led.set_rgb(0, 0, 0)


def wake_screen():
    global screen_off, last_activity_ms
    if screen_off:
        display.set_backlight(0.8)
        screen_off = False
        show_mode()
    last_activity_ms = time.ticks_ms()


def show_mode():
    if screen_off:
        turn_screen_off()
        return

    if battery_low():
        draw_low_battery()
        return

    if mode == MODE_COUNTDOWN:
        led.set_rgb(0, 255, 0)
        draw_countdown()
    elif mode == MODE_BREAKUP_DATE:
        led.set_rgb(255, 80, 80)
        draw_breakup_date()
    elif mode == MODE_RELINQUISH_DATE:
        led.set_rgb(0, 0, 255)
        draw_relinquishment_date()
    elif mode == MODE_FIREWORKS:
        led.set_rgb(255, 180, 0)
    elif mode == MODE_PARTICIPANT:
        led.set_rgb(255, 0, 255)
        draw_participant()
    elif mode == MODE_PROJECT:
        led.set_rgb(255, 255, 0)
        draw_project()


show_mode()

last_a = button_a.read()
last_b = button_b.read()
last_x = button_x.read()
last_y = button_y.read()

last_countdown_refresh = time.ticks_ms()
last_activity_ms = time.ticks_ms()

while True:
    if screen_off:
        if button_a.read() or button_b.read() or button_x.read() or button_y.read():
            wake_screen()
        time.sleep(0.1)
        continue

    current_a = button_a.read()
    current_b = button_b.read()
    current_x = button_x.read()
    current_y = button_y.read()

    any_button_pressed = (
        (current_a and not last_a) or
        (current_b and not last_b) or
        (current_x and not last_x) or
        (current_y and not last_y)
    )

    if any_button_pressed:
        last_activity_ms = time.ticks_ms()

    if time.ticks_diff(time.ticks_ms(), last_activity_ms) > 300000:
        turn_screen_off()
        screen_off = True
        last_a = current_a
        last_b = current_b
        last_x = current_x
        last_y = current_y
        continue

    if not end_flag and not counting_up and mode == MODE_COUNTDOWN:
        if days_until_target(2032, 8, 12) <= 0:
            end_flag = True
            midpoint_state = MIDPOINT_MESSAGE
            data_collection_complete = True

    if midpoint_state == MIDPOINT_MESSAGE:
        led.set_rgb(255, 200, 0)
        draw_data_complete()
        if any_button_pressed:
            midpoint_state = MIDPOINT_PROMPT
            time.sleep(0.15)

    elif midpoint_state == MIDPOINT_PROMPT:
        led.set_rgb(255, 255, 255)
        draw_attachment_prompt()

        if current_a and not last_a:
            draw_hypothesis_confirmed()
            time.sleep(1.5)
            turn_screen_off()
            screen_off = True

        if current_x and not last_x:
            draw_hypothesis_falsified()
            time.sleep(1.5)
            midpoint_state = MIDPOINT_REASSESS_ASK

    elif midpoint_state == MIDPOINT_REASSESS_ASK:
        draw_data_reassessed_ask()

        if current_a and not last_a:
            midpoint_state = MIDPOINT_REASSESS_OPTIONS
            time.sleep(0.15)

    elif midpoint_state == MIDPOINT_REASSESS_OPTIONS:
        draw_reassess_options()

        if current_a and not last_a:
            counting_up = False
            end_flag = False
            midpoint_state = MIDPOINT_DONE
            mode = MODE_COUNTDOWN
            display.set_backlight(0.8)
            show_mode()
            time.sleep(0.15)

        if current_b and not last_b:
            counting_up = True
            end_flag = False
            midpoint_state = MIDPOINT_DONE
            mode = MODE_COUNTDOWN
            display.set_backlight(0.8)
            show_mode()
            time.sleep(0.15)

        if current_y and not last_y:
            turn_screen_off()
            screen_off = True

    else:
        if current_a and not last_a:
            mode = MODE_BREAKUP_DATE if mode == MODE_COUNTDOWN else MODE_COUNTDOWN
            show_mode()
            time.sleep(0.15)

        if current_b and not last_b:
            mode = MODE_RELINQUISH_DATE if mode == MODE_BREAKUP_DATE else MODE_RELINQUISH_DATE
            show_mode()
            time.sleep(0.15)

        if current_x and not last_x:
            mode = MODE_PARTICIPANT
            show_mode()
            time.sleep(0.15)

        if current_y and not last_y:
            mode = MODE_PROJECT
            show_mode()
            time.sleep(0.15)

        if mode == MODE_FIREWORKS:
            draw_firework_frame()
            time.sleep(0.12)

        if mode == MODE_COUNTDOWN and time.ticks_diff(time.ticks_ms(), last_countdown_refresh) > 60000:
            draw_countdown()
            last_countdown_refresh = time.ticks_ms()

    last_a = current_a
    last_b = current_b
    last_x = current_x
    last_y = current_y
    time.sleep(0.01)

