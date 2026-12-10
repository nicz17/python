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
from BaseWidgets import Label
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
        self.chart = SimpleBarChart(524, 50, '#10d020', cbkSelection, self.onHover)
        self.status = 'Status'
        self.month = None
        self.data = []

    def loadData(self, month: int, year: int, photos: list[PhotoInfo]):
        self.month = month
        days = calendar.monthrange(year, month)[1]
        self.log.info(f'Loading {len(photos)} photos for {month}.{year} with {days} days')
        self.data = []
        for i in range(days):
            self.data.append(MonthPicCount(i+1))

        for photo in photos:
            dtAt = DateTools.timestampToDatetimeUTC(photo.getShotAt())
            self.data[dtAt.day-1].addPic(photo)

        self.chart.loadData(self.data)
        count = f' : {len(photos)} photos'
        smonth = TextTools.upperCaseFirst(DateTools.aMonthFr[month-1])
        self.status = f'{smonth} {year}{count}'
        self.lblStatus.setText(self.status)

    def onHover(self, count: MonthPicCount):
        """Callback for chart hover."""
        msg = self.status
        if count:
            month = DateTools.aMonthFr[self.month-1]
            loc = f' à {count.firstPic.getCloseTo()}' if count.firstPic else ''
            msg = f'{count.getIdx()} {month} : {count.getValue()} photos{loc}'
        self.lblStatus.setText(msg)

    def createWidgets(self, parent: ttk.Frame):
        self.frmMain = ttk.Frame(parent)
        self.frmMain.pack(pady=3)
        self.chart.createWidgets(self.frmMain, 0, 0)
        self.lblStatus = Label(self.frmMain, self.status).pack(0, 0)
        self.lblStatus.setColor('gray')
