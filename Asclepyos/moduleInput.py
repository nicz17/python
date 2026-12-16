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
        super().__init__(parent, 'Saisie')

    def onSave(self, value: WeightValue):
        """Save a new weight value."""
        self.log.info(f'Saving {value}')
        self.manager.saveWeightValue(value)
        self.editor.loadData(value)
        # TODO redraw chart

    def loadData(self):
        latest = self.manager.getLatestWeight()
        value = WeightValue(DateTools.nowDatetime(), latest, None)
        self.editor.loadData(value)
        try:
            df = self.manager.getWeightData()
            # TODO move to a chart widget
            fig = Figure(figsize=(6,4), dpi=100)
            bgcolor = '#e0e0e0'
            ax = fig.add_subplot(111)
            ax.set_facecolor(bgcolor)
            fig.patch.set_facecolor(bgcolor)
            ax.xaxis.set_major_formatter(mpldates.DateFormatter("%d.%m"))
            df.plot(x='date', y='poids', yerr='inc', ax=ax, legend=False)
            canvas = FigureCanvasTkAgg(fig, master=self.frmRight)
            canvas.get_tk_widget().pack()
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


