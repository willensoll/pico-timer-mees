from machine import ADC, Pin

vsys = ADC(Pin(29))
charging = Pin(24, Pin.IN)

conversion_factor = 3 * 3.3 / 65535
full_battery = 4.2
empty_battery = 2.8

def read_battery_voltage():
    sensor_value = vsys.read_u16()
    return sensor_value * conversion_factor

def battery_percentage():
    voltage = read_battery_voltage()
    pct = 100 * ((voltage - empty_battery) / (full_battery - empty_battery))
    if pct < 0:
        pct = 0
    if pct > 100:
        pct = 100
    return pct

def is_charging():
    return charging.value() == 1

def battery_low(threshold=3.55):
    return read_battery_voltage() < threshold

