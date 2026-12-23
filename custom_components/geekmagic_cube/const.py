"""Constants for GeekMagic Cube integration."""

DOMAIN = "geekmagic_cube"
DEFAULT_NAME = "GeekMagic Cube"
DEFAULT_SCAN_INTERVAL = 30
CONF_HOST = "host"

# App mapping as reported/controlled by the device firmware
APP_OPTIONS = {
    "none": -1,
    "bitcoin": 0,
    "stocks": 1,
    "weather": 2,
    "picture": 3,
    "monitor": 4,
    "clock": 5,
    "ideas": 6,
}
APP_NAMES = {v: k for k, v in APP_OPTIONS.items()}
