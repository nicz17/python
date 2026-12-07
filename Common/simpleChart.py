"""
 A simple chart widget collection in Tkinter.
"""

__author__ = "Nicolas Zwahlen"
__copyright__ = "Copyright 2026 N. Zwahlen"
__version__ = "1.0.0"

import logging
import tkinter as tk

class SimpleBarChart:
    log = logging.getLogger('SimpleBarChart')

    def __init__(self, width=600, height=400, colorfg='#10d020', cbkSelection=None):
        self.cbkSelection = cbkSelection
        self.width = width
        self.height = height
        self.barw = 16
        self.yscale = 12.0
        self.colorfg = colorfg
        self.data = None

    def onClick(self, event):
        x = event.x
        ibar = x//self.barw
        value = self.data[ibar]
        self.log.info(f'Clicked on chart at x={x} value {value}')
        if self.cbkSelection:
            self.cbkSelection(value)

    def loadData(self, data):
        if not data or len(data) == 0:
            self.log.error('No data to render')
            return
        
        self.data = data
        self.barw = self.width//len(data)
        xmin = min([v.getIdx() for v in data])
        ymax = max([v.getValue() for v in data])
        self.yscale = self.height//ymax
        self.log.info(f'Rendering {len(data)} bars width {self.barw} scale {self.yscale}')
        for value in data:
            x = self.barw*(value.getIdx() - xmin)
            y = self.yscale*value.getValue()
            self.drawBar(x, y)

    def drawBar(self, x: int, y: int):
        if y <= 0:
            return
        self.canvas.create_rectangle(x, self.height, x+self.barw, self.height-y, fill=self.colorfg, width=0)

    def createWidgets(self, parent: tk.Frame):
        self.canvas = tk.Canvas(parent, width=self.width, height=self.height)
        self.canvas.bind('<ButtonRelease-1>', self.onClick)
        self.canvas.pack()

