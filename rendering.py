from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from rgbmatrix import RGBMatrix, RGBMatrixOptions

screen_width = 128
screen_height = 64
font_size = 10
font_name = "/usr/share/fonts/truetype/msttcorefonts/Arial.ttf"
font_fill = "white"
base_dir = Path(__file__).resolve().parent
logo_dir = base_dir / "logo"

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

def display(display_state, display_data):
    image = Image.new("RGB", (screen_width, screen_height), "black")
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype(font_name, font_size)
    font_small = ImageFont.truetype(font_name, 8)
    font_big = ImageFont.truetype(font_name,12)

    away_team = display_data.get("away_team")
    home_team = display_data.get("home_team")
    away_logo_path = logo_dir / f"{away_team}.png"
    home_logo_path = logo_dir / f"{home_team}.png"
    away_logo = Image.open(away_logo_path).convert("RGBA")
    home_logo = Image.open(home_logo_path).convert("RGBA")

    if display_state in ["LIVE","CRIT"]:
        draw.text(
            (20,5),
            display_data.get("away_team"),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (108,5),
            display_data.get("home_team"),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (20,55),
            display_data.get("away_team_score"),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (108,55),
            display_data.get("home_team_score"),
            font=font,
            fill=font_fill,
            anchor='mm'
        )
        draw.text(
            (64,20),
            display_data.get("period"),
            font=font_small,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (64,32),
            display_data.get('game_clock'),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        image.paste(away_logo, (20 - away_logo.width // 2,32 - away_logo.height // 2), away_logo)
        image.paste(home_logo, (108 - home_logo.width // 2, 32 - home_logo.height // 2), home_logo)
        image.save(base_dir / "scoreboard.png")
        #matrix.SetImage(image.convert("RGB"))
        print(f'Game Clock: {display_data.get("game_clock")}')
    elif display_state == "OFF":
        draw.text(
            (20,10),
            display_data.get("away_team"),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (64,35),
            "VS",
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (108,10),
            display_data.get("home_team"),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (64,58),
            display_data['venue'],
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (64,10),
            display_data.get("game_date"),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (64,20),
            display_data.get("start_time"),
            font=font_small,
            fill=font_fill,
            anchor="mm"
        )
        image.paste(away_logo,(20 - away_logo.width // 2,32 - away_logo.height // 2),away_logo)
        image.paste(home_logo,(108 - home_logo.width // 2,32 - home_logo.height // 2),home_logo)
        image.save(base_dir / "scoreboard.png")
        #matrix.SetImage(image.convert("RGB"))
    elif display_state == "PRE":
        draw.text(
            (20,10),
            display_data.get("away_team"),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (64,35),
            "VS",
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (108,10),
            display_data.get("home_team"),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (64,58),
            display_data['venue'],
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (64,8),
            "Starting",
            font=font_small,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (64,14),
            "Soon",
            font=font_small,
            fill=font_fill,
            anchor='mm'
        )
        draw.text(
            (64,20),
            display_data.get("start_time"),
            font=font_small,
            fill=font_fill,
            anchor="mm"
        )
        image.paste(away_logo,(20 - away_logo.width // 2,32 - away_logo.height // 2),away_logo)
        image.paste(home_logo,(108 - home_logo.width // 2,32 - home_logo.height//2),home_logo)
        image.save(base_dir / "scoreboard.png")
        #matrix.SetImage(image.convert("RGB"))
    elif display_state == "POST":
        draw.text(
            (20,10),
            display_data.get("away_team"),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (108,10),
            display_data.get("home_team"),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (64,25),
            "Final Score",
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (20,55),
            str(display_data.get("away_team_score")),
            font=font,
            fill=font_fill,
            anchor="mm"
        )
        draw.text(
            (108,55),
            str(display_data.get("home_team_score")),
            font=font,
            fill=font_fill,
            anchor='mm'
        )
        image.paste(away_logo,(20 - away_logo.width // 2,32 - away_logo.height // 2),away_logo)
        image.paste(home_logo,(108 - home_logo.width // 2,32 - home_logo.height // 2),home_logo)
        image.save(base_dir / "scoreboard.png")
        #matrix.SetImage(image.convert("RGB"))