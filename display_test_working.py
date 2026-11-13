from rgbmatrix import RGBMatrix, RGBMatrixOptions
from PIL import Image
from pathlib import Path
import time

base_dir = Path(__file__).resolve().parent

options = RGBMatrixOptions()
options.rows = 64
options.cols = 128
options.chain_length = 1
options.parallel = 1

options.row_address_type = 0
options.led_rgb_sequence = "BGR"

options.hardware_mapping = "regular"
options.gpio_slowdown = 4

options.multiplexing = 0

options.brightness = 20

image = Image.open(base_dir / "scoreboard.png").convert("RGB")
#image = Image.new("RGB", (128,192), (255, 0, 0))

options.disable_hardware_pulsing = True

matrix = RGBMatrix(options=options)

print(f"Image Dimensions: {image.size}")

matrix.SetImage(image)

print("Displaying scoreboard!")

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    matrix.Clear()
