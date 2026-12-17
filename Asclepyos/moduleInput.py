"""
 Asclepyos module for user data input.
"""

__author__ = "Nicolas Zwahlen"
__copyright__ = "Copyright 2026 N. Zwahlen"
__version__ = "1.0.0"

import logging
import DateTools
import matplotlib.dates as mpldates

from autoEditor import AutoEditor
from BaseWidgets import Label
from manager import AsclepyosManager, AsclepyosException
from weight import WeightValue
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from TabsApp import TabsApp, TabModule


class ModuleInput(TabModule):
    """Module for data input."""
    log = logging.getLogger('ModuleInput')

    def __init__(self, parent: TabsApp) -> None:
        """Constructor."""
        self.app = parent
        self.manager = AsclepyosManager()
        self.editor = AutoEditor('Poids', WeightValue, self.onSave)
        self.canvas = None
        self.ax = None
        super().__init__(parent, 'Saisie')

    def onSave(self, value: WeightValue):
        """Save a new weight value."""
        self.log.info(f'Saving {value}')
        self.manager.saveWeightValue(value)
        self.editor.loadData(value)

        # Redraw chart
        df = self.manager.getWeightData()
        self.ax.clear()
        df.plot(x='date', y='poids', yerr='inc', ax=self.ax, legend=False)
        self.canvas.draw()

    def loadData(self):
        # Load editor with current datetime and latest weight value
        latest = 82.5
        try:
            latest = self.manager.getLatestWeight()
        except AsclepyosException as exc:
            self.log.error(f'Failed to load dataframe: {exc}')
        value = WeightValue(DateTools.nowDatetime(), latest, None)
        self.editor.loadData(value)

        # Last value label
        lastat = self.manager.getLatestWeightAt()
        dur = f'il y a {DateTools.getDurationSince(lastat)}'
        sat = DateTools.datetimeToString(lastat, '%d.%m.%Y %H:%M')
        self.lblLast.setText(f'Dernière valeur le {sat}, {dur}')

        # Load chart
        try:
            df = self.manager.getWeightData()
            # TODO move to a chart widget
            fig = Figure(figsize=(6,4), dpi=100)
            bgcolor = '#e0e0e0'
            self.ax = fig.add_subplot(111)
            self.ax.set_facecolor(bgcolor)
            fig.patch.set_facecolor(bgcolor)
            self.ax.xaxis.set_major_formatter(mpldates.DateFormatter("%d.%m"))
            df.plot(x='date', y='poids', yerr='inc', ax=self.ax, legend=False)
            self.canvas = FigureCanvasTkAgg(fig, master=self.frmRight)
            self.canvas.get_tk_widget().pack()
        except AsclepyosException as exc:
            self.log.error(f'Failed to load dataframe: {exc}')
            self.addErrorLabel(self.frmRight, exc)
    
    def createWidgets(self):
        """Create user widgets."""
        self.createLeftRightFrames()
        self.editor.addField('Date', WeightValue.getAt)
        self.editor.addField('Poids', WeightValue.getValue, 'kg', 1)
        self.editor.addField('Remarque', WeightValue.getComment)
        self.editor.createWidgets(self.frmLeft)
        self.lblLast = Label(self.frmLeft, 'Dernière valeur').pack(side='top')


