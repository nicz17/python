"""
 Asclepyos module for user data input.
"""

__author__ = "Nicolas Zwahlen"
__copyright__ = "Copyright 2026 N. Zwahlen"
__version__ = "1.0.0"

import logging
import DateTools

from autoEditor import AutoEditor
from BaseWidgets import Label
from manager import AsclepyosManager, AsclepyosException
from weight import BMIValue, WeightValue, WeightStats
from simpleChart import SimpleTimeChart, TargetBar
from TabsApp import TabsApp, TabModule
from tkinter import ttk


class ModuleInput(TabModule):
    """Module for data input."""
    log = logging.getLogger('ModuleInput')

    def __init__(self, parent: TabsApp) -> None:
        """Constructor."""
        self.app = parent
        self.manager = AsclepyosManager()
        self.editor = AutoEditor('Saisie de poids', WeightValue, self.onSave)
        self.edstat = AutoEditor('Mesures', WeightStats)
        self.widbmi = WidgetBMI()
        self.chart = SimpleTimeChart((8, 4), linreg=True)
        super().__init__(parent, 'Poids')

    def onSave(self, value: WeightValue):
        """Save a new weight value."""
        self.log.info(f'Saving {value}')
        self.manager.saveWeightValue(value)
        self.loadData()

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

        # BMI widget
        self.widbmi.loadData(self.manager.getCurrentBMI())

        # Weight chart
        self.loadChart()

    def loadChart(self):
        # Load chart and statts
        try:
            df = self.manager.getWeightData()
            self.chart.loadData(df, 'date', 'poids', 'inc')
            self.edstat.loadData(WeightStats(df))
        except AsclepyosException as exc:
            self.log.error(f'Failed to load dataframe: {exc}')
            self.addErrorLabel(self.frmRight, exc)
    
    def createWidgets(self):
        """Create user widgets."""
        self.createLeftRightFrames()

        self.editor.addField('Date', WeightValue.getAt)
        self.editor.addField('Poids', WeightValue.getValue, 'kg', 1)
        self.editor.addField('Remarque', WeightValue.getComment)
        self.editor.createWidgets(self.frmLeft, pady=6)
        self.lblLast = Label(self.editor.frmMain, 'Dernière valeur').grid(0, 2)

        self.widbmi.createWidgets(self.frmLeft)

        self.edstat.addField('Nombre', WeightStats.getSize)
        self.edstat.addField('Durée', WeightStats.getDuration)
        self.edstat.addField('Moyenne', WeightStats.getMean, 'kg', 2)
        self.edstat.addField('Ecart-type', WeightStats.getStandardDev, 'kg', 2)
        self.edstat.addField('Tendance', WeightStats.getSlope, 'g/jour', 1)
        self.edstat.createWidgets(self.frmLeft, pady=6)

        self.chart.createWidgets(self.frmRight)

class WidgetBMI:
    def __init__(self):
        self.editor = AutoEditor('Indice de masse corporelle (IMC)', BMIValue)
        target = 21.75
        self.targetbar = TargetBar(340, 25, target-10.0, target+10.0, target)

    def loadData(self, bmi: BMIValue):
        self.editor.loadData(bmi)
        self.targetbar.loadData(bmi.getBMI())

    def createWidgets(self, parent: ttk.Frame):
        self.editor.addField('IMC', BMIValue.getBMI, 'kg/m2', 1)
        self.editor.addField('Poids maximal', BMIValue.getWeightMax, 'kg', 1)
        self.editor.addField('Poids idéal', BMIValue.getWeightIdeal, 'kg', 1)
        self.editor.addField('Corpulence', BMIValue.getNorm)
        self.editor.createWidgets(parent, 0, 12)
        frmBar = ttk.Frame(self.editor.frmMain)
        frmBar.grid(row=1, column=0, padx=4, pady=4)
        self.targetbar.createWidgets(frmBar)
