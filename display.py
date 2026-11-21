from rgbmatrix import RGBMatrix, RGBMatrixOptions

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
options.brightness = 50
options.disable_hardware_pulsing = True
options.drop_privileges = False
matrix = RGBMatrix(options=options)

def dispaly_frame(image):
    matrix.SetImage(image.convert("RGB"))