"""
 Asclepyos module for user data input.
"""

__author__ = "Nicolas Zwahlen"
__copyright__ = "Copyright 2026 N. Zwahlen"
__version__ = "1.0.0"

import logging
import DateTools

from manager import AsclepyosManager, AsclepyosException
from autoEditor import AutoEditor
from TabsApp import TabsApp, TabModule
from weight import WeightValue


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
        self.log.info(f'Saving {value}')

    def loadData(self):
        value = WeightValue(DateTools.nowDatetime(), 82.4, None)
        self.editor.loadData(value)
    
    def createWidgets(self):
        """Create user widgets."""
        self.createLeftRightFrames()
        self.editor.addField('Date', WeightValue.getAt)
        self.editor.addField('Poids', WeightValue.getValue, 'kg', 1)
        self.editor.addField('Remarque', WeightValue.getComment)
        self.editor.createWidgets(self.frmLeft)


