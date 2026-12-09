"""
A collection of widgets specialised for the Pynorpa app.
"""

__author__ = "Nicolas Zwahlen"
__copyright__ = "Copyright 2026 N. Zwahlen"
__version__ = "1.0.0"

import calendar
import datetime as dt
import logging
from tkinter import ttk

import DateTools
import TextTools
from iconFactory import IconFactory
from simpleChart import SimpleBarChart
from PhotoInfo import PhotoInfo


class MonthPicCount:
    """Container class to store number of pictures by day of the month."""
    log = logging.getLogger('MonthPicCount')

    def __init__(self, idx: int):
        self.idx = idx
        self.count = 0
        self.firstPic = None

    def addPic(self, pic):
        self.count += 1
        if self.firstPic is None:
            self.firstPic = pic

    def getIdx(self) -> int:
        return self.idx

    def getValue(self) -> int:
        return self.count

    def __str__(self):
        return f'MonthPicCount {self.idx}: {self.count}'

class MonthPicCountChart:
    """Widget displaying of SimpleBarChart of picture counts."""
    log = logging.getLogger('MonthPicCountChart')

    def __init__(self, cbkSelection):
        self.chart = SimpleBarChart(524, 50, '#10d020', cbkSelection)
        self.data = []

    def loadData(self, month: int, year: int, photos: list[PhotoInfo]):
        days = calendar.monthrange(year, month)[1]
        self.log.info(f'laoding {len(photos)} photos for {month}.{year} with {days} days')
        self.data = []
        for i in range(days):
            self.data.append(MonthPicCount(i+1))

        for photo in photos:
            dtAt = DateTools.timestampToDatetimeUTC(photo.getShotAt())
            self.data[dtAt.day-1].addPic(photo)

        self.chart.loadData(self.data)

    def createWidgets(self, parent: ttk.Frame):
        self.chart.createWidgets(parent, 0, 4)
