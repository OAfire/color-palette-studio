import colorsys
import random


def _hex_from_hsl(hue, saturation, lightness):
    red, green, blue = colorsys.hls_to_rgb(hue / 360, lightness, saturation)
    return f"#{round(red * 255):02X}{round(green * 255):02X}{round(blue * 255):02X}"


def randomize_palette(colors, locked):
    count = len(colors)
    base_hue = random.randrange(360)
    harmony = random.choice(("analogous", "complementary", "triadic"))
    step = {"analogous": 24, "complementary": 180, "triadic": 120}[harmony]
    lightness = (0.32, 0.44, 0.57, 0.70, 0.82, 0.38, 0.62, 0.76)
    saturation = random.uniform(0.42, 0.78)
    generated = []

    for position in range(count):
        if locked[position]:
            generated.append(colors[position])
            continue
        group = position % 3 if harmony == "triadic" else position % 2
        hue = (base_hue + step * group + random.randrange(-9, 10)) % 360
        generated.append(
            _hex_from_hsl(hue, saturation, lightness[position % len(lightness)])
        )

    return generated
