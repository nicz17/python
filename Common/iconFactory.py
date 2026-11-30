"""
Module to generate basic icon images.
"""

__author__ = "Nicolas Zwahlen"
__copyright__ = "Copyright 2024 N. Zwahlen"
__version__ = "1.1.0"

import logging
from PIL import Image, ImageDraw, ImageTk


class IconFactory():
    """Class IconFactory"""
    log = logging.getLogger('IconFactory')

    def __init__(self):
        """Constructor."""
        pass

    def generateSquareIcon(self, size: int, margin: int, rgb: tuple) -> Image.Image:
        """Generate a monochrome square icon"""
        self.log.info(f'Generating {size}+{margin}x{size}px square icon color RGB{rgb}')
        #img = Image.new('RGB', (size, size), rgb)
        img = Image.new('RGBA', (size+margin, size), (256, 256, 256, 0))
        draw = ImageDraw.Draw(img)
        #draw.rounded_rectangle((0, 0, size-1, size-1), 0, rgb)
        border = self.darken(rgb)
        draw.rectangle((0, 0, size-1, size-1), fill=rgb, outline=border, width=1)
        return img

    def hexToRGB(self, hex: str):
        """Transform a hex color code to a RGB triplet."""
        shex = hex.lstrip('#')
        rgb = tuple(int(shex[i:i+2], 16) for i in (0, 2, 4))
        return rgb
    
    def darken(self, rgb: tuple, factor=0.8) -> tuple:
        """Darken the RGB tuple by the specified factor."""
        return tuple([int(factor*color) for color in rgb])
    
    def toTkImage(self, img: Image.Image) -> ImageTk.PhotoImage:
        return ImageTk.PhotoImage(img)

    def __str__(self):
        return 'IconFactory'


def testIconFactory():
    """Unit test for IconFactory"""
    IconFactory.log.info("Testing IconFactory")
    fact = IconFactory()
    fact.generateSquareIcon(16, '#4217f0')

if __name__ == '__main__':
    logging.basicConfig(format="%(levelname)s %(name)s: %(message)s",
        level=logging.INFO, handlers=[logging.StreamHandler()])
    testIconFactory()
