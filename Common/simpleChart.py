"""
 A simple chart widget collection in Tkinter.
"""

__author__ = "Nicolas Zwahlen"
__copyright__ = "Copyright 2026 N. Zwahlen"
__version__ = "1.0.0"

import logging
import math
import numpy as np
import tkinter as tk
import pandas as pd
import matplotlib.dates as mpldates

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from Palette import GreenRedPalette


class SimpleBarChart:
    """A simple bar chart rendered on a Tk.Canvas."""
    log = logging.getLogger('SimpleBarChart')

    def __init__(self, width=600, height=400, colorfg='#10d020', cbkSelection=None, cbkHover=None):
        self.cbkSelection = cbkSelection
        self.cbkHover = cbkHover
        self.width = width
        self.height = height
        self.barw = 16
        self.yscale = 12.0
        self.xmargin = 0
        self.colorfg = colorfg
        self.colorbg = '#f6f4f2'
        self.colorbd = self.rgbToHex(self.darken(self.hexToRGB(colorfg)))
        self.data = None
        self.hover = None

    def onClick(self, event):
        value = self.getValueAt(event.x)
        self.log.info(f'Clicked on chart at x={event.x} value {value}')
        if self.cbkSelection:
            self.cbkSelection(value)

    def onHover(self, event):
        value = self.getValueAt(event.x)
        if value != self.hover:
            self.hover = value
            self.log.debug(f'Hover over {value}')
            if self.cbkHover:
                self.cbkHover(self.hover)

    def getValueAt(self, x: int) -> object:
        ibar = (x-self.xmargin)//self.barw
        return self.data[ibar] if ibar >= 0 and ibar < len(self.data) else None

    def loadData(self, data):
        self.canvas.delete('all')

        # Draw chart border
        colorbd = '#e6e4e2'
        self.canvas.create_line(1, 1, 1, self.height, width=1, fill=colorbd)
        self.canvas.create_line(self.width, 1, self.width, self.height, width=1, fill=colorbd)
        self.canvas.create_line(1, 1, self.width, 1, width=1, fill=colorbd)
        self.canvas.create_line(1, self.height, self.width, self.height, width=1, fill=colorbd)

        if not data or len(data) == 0:
            self.log.info('No data to render')
            return
        
        self.data = data
        self.barw = self.width//len(data)
        self.xmargin = (self.width - len(data)*self.barw)//2
        xmin = min([v.getIdx() for v in data])
        ymax = max([v.getValue() for v in data])
        self.yscale = (self.height-3)/ymax
        self.log.info(f'Rendering {len(data)} bars width {self.barw} scale {self.yscale} xmargin {self.xmargin}')
        for value in data:
            x = self.barw*(value.getIdx() - xmin) + self.xmargin
            y = self.yscale*value.getValue()
            self.drawBar(x, y)

    def drawBar(self, x: int, y: int):
        if y <= 0:
            return
        self.canvas.create_rectangle(x, self.height, x+self.barw, self.height-y, 
                                     fill=self.colorfg, width=1, outline=self.colorbd)

    def hexToRGB(self, hex: str) -> tuple:
        """Transform a hex color code to a RGB triplet."""
        shex = hex.lstrip('#')
        rgb = tuple(int(shex[i:i+2], 16) for i in (0, 2, 4))
        return rgb

    def rgbToHex(self, rgb: tuple) -> str:
        """Transform an RGB tuple to a hex color code."""
        return '#%02x%02x%02x' % (rgb[0], rgb[1], rgb[2])
    
    def darken(self, rgb: tuple, factor=0.8) -> tuple:
        """Darken the RGB tuple by the specified factor."""
        return tuple([int(factor*color) for color in rgb])

    def createWidgets(self, parent: tk.Frame, padx=0, pady=0):
        self.canvas = tk.Canvas(parent, width=self.width, height=self.height, bg=self.colorbg)
        self.canvas.bind('<ButtonRelease-1>', self.onClick)
        self.canvas.bind('<Motion>', self.onHover)
        self.canvas.pack(padx=padx, pady=pady)

class SimpleTimeChart:
    """A time-series chart rendered with MatPlotLib."""
    log = logging.getLogger('SimpleTimeChart')

    def __init__(self, size=(6, 4), bgcolor='#e0e0e0', linreg=False):
        """Constructor."""
        self.fig = Figure(figsize=size, dpi=100, facecolor=bgcolor, tight_layout=True)
        self.bgcolor = bgcolor
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor(bgcolor)
        self.linreg = linreg
        self.linregCoeffs = None

    def loadData(self, df: pd.DataFrame, xcol: str, ycol: str, yerr=None):
        self.ax.clear()
        self.ax.xaxis.set_major_formatter(mpldates.DateFormatter("%d.%m"))
        df.plot(x=xcol, y=ycol, yerr=yerr, ax=self.ax, legend=False)

        if self.linreg:
            self.plotLinreg(df, xcol, ycol)

        self.canvas.draw()
        
    def plotLinreg(self, df: pd.DataFrame, xcol: str, ycol: str):
        """Plot a linear regression of df."""
        dfLinreg = df.copy()
        t0 = pd.Timestamp(df[xcol][0]).timestamp()
        dfLinreg['ord'] = df[xcol].map(pd.Timestamp.timestamp) - t0
        fit = np.polyfit(dfLinreg['ord'], dfLinreg[ycol], 1)
        poly = np.poly1d(fit)
        self.linregCoeffs = poly.coeffs
        dfLinreg['yfit'] = pd.Series(poly(dfLinreg['ord']))
        dfLinreg.plot(x=xcol, y='yfit', ax=self.ax, legend=False)

    def getLinRegCoeffs(self):
        return self.linregCoeffs

    def createWidgets(self, parent: tk.Frame, padx=0, pady=0):
        self.canvas = FigureCanvasTkAgg(self.fig, master=parent)
        self.canvas.get_tk_widget().pack(padx=padx, pady=pady)

class TargetBar:
    """A colored range with a target value."""
    log = logging.getLogger('TargetBar')

    def __init__(self, width=600, height=25, min=0, max=1, target=0.5, sigma=0.3):
        self.palette = GreenRedPalette()
        self.width = width
        self.height = height
        self.min = min
        self.max = max
        self.target = target
        self.sigma = sigma
        self.colorbg = 'white'

    def loadData(self, value: float):
        """Draws a vertical line at value in the bar."""
        self.canvas.delete('all')

        # Fill canvas with gaussian bg colors, green near target, red elsewhere
        xt = self.width*(self.target-self.min)/(self.max-self.min)
        for x in range(self.width):
            v = (xt-x)/self.width
            sig = self.sigma
            g = math.exp(-(v*v)/(sig*sig))
            color = self.palette.getColorHex(1.0-g)
            self.log.debug(f'x={x}px v={v:.2f} g={g:.2f} color={color}')
            self.canvas.create_line(x, 0, x, self.height+1, fill=color)

        # Draw a vertical black line at value
        x = self.width*(value-self.min)/(self.max-self.min)
        if x>0 and x<=self.width:
            self.canvas.create_line(x, 0, x, self.height+1, fill='black')

    def createWidgets(self, parent: tk.Frame, padx=0, pady=0):
        self.canvas = tk.Canvas(parent, width=self.width, height=self.height, bg=self.colorbg)
        self.canvas.pack(padx=padx, pady=pady)
