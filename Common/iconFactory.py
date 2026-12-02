"""
Module to generate basic icon images.
"""

__author__ = "Nicolas Zwahlen"
__copyright__ = "Copyright 2024 N. Zwahlen"
__version__ = "1.1.0"

import logging
import os
from PIL import Image, ImageDraw, ImageTk
from pathlib import Path


class IconFactory():
    """Class IconFactory"""
    log = logging.getLogger('IconFactory')
    dirIcons = f'{Path.home()}/prog/icons'

    def __init__(self):
        """Constructor."""
        pass

    def loadIcon(self, name: str) -> Image.Image:
        """Loads an icon image from a name like 'save'."""
        file = f'{self.dirIcons}/{name}.png'
        if os.path.exists(file):
            return Image.open(file, mode="r") 
        else:
            self.log.error('Could not find icon image %s', file)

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

    def toGrayScale(self, img: Image.Image) -> Image.Image:
        """Transform image to grayscale, preserving transparency."""
        return img.convert('LA').convert('RGBA')
        # draw = img.load()
        # width, height = img.size
        # for x in range(width):
        #     for y in range(height):
        #         # Get the value as (r, g, b) using draw[x, y] and then average it
        #         gray = int(sum(draw[x, y])/3)
        #         draw[x, y] = (gray, gray, gray)
        # return img

    def hexToRGB(self, hex: str) -> tuple:
        """Transform a hex color code to a RGB triplet."""
        shex = hex.lstrip('#')
        rgb = tuple(int(shex[i:i+2], 16) for i in (0, 2, 4))
        return rgb
    
    def darken(self, rgb: tuple, factor=0.8) -> tuple:
        """Darken the RGB tuple by the specified factor."""
        return tuple([int(factor*color) for color in rgb])
    
    def toTkImage(self, img: Image.Image) -> ImageTk.PhotoImage:
        """Create a Tk image from a PIL image."""
        if img:
            return ImageTk.PhotoImage(img)
        return None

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
