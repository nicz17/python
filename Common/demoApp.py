"""
 A TabsApp Demo for testing.
"""

__author__ = "Nicolas Zwahlen"
__copyright__ = "Copyright 2026 N. Zwahlen"
__version__ = "1.0.2"

import datetime
import glob
import inspect
import logging
import os
import pandas as pd
import random
import tkinter as tk
from pathlib import Path
from tkinter import ttk
from PIL import ImageTk

import DateTools
from autoEditor import AutoEditor
from BaseTable import AdvTable, TableColumn
from BaseTree import BaseTree, AdvTree
from BaseWidgets import SearchBar, MonthYearSelector, Button, IconButton, BaseEditor, Label, ProgressBar
from calendarWidget import CalendarWidget, CalendarItem
from gridTable import GridTable
from iconFactory import IconFactory
from mapWidget import MapWidget
from LatLonZoom import LatLon
from ModalDialog import ModalDialog
from NameGen import NameGen
from Palette import Palette, BlueGoldPalette
from simpleChart import SimpleBarChart, SimpleTimeChart
from TabsApp import TabsApp, TabModule
from Timer import Timer


class DataDemo:
    """Container class for demo data."""
    def __init__(self, idx: int, name: str, desc: str, text: str):
        self.idx = idx
        self.name = name
        self.desc = desc
        self.text = text
        self.at = 1000*(1650000 + 200000*random.random())
        self.dtat = DateTools.timestampToDatetimeUTC(self.at)
        self.score = random.randint(1, 100)

    def getIdx(self) -> str:
        return str(self.idx)

    def getName(self) -> str:
        return self.name
    
    def getDesc(self) -> str:
        return self.desc

    def setDesc(self, desc: str):
        self.desc = desc

    def getText(self) -> str:
        return self.text

    def setText(self, text: str):
        self.text = text
    
    def getAt(self) -> float:
        return self.at

    def getDtAt(self) -> datetime.datetime:
        return self.dtat

    def setAt(self, at: float):
        self.at = at
    
    def getAtStr(self) -> str:
        return DateTools.timestampToString(self.at)

    def isFuture(self) -> bool:
        return self.at > DateTools.now()

    def getScore(self) -> int:
        return self.score

    def setScore(self, score: int):
        self.score = score

    def __str__(self):
        return f'DataDemo {self.idx} {self.name} {self.desc} len {len(self.text)}'

class TableDemo(AdvTable):
    log = logging.getLogger('TableDemo')

    def __init__(self, cbkSelection=None):
        super().__init__(cbkSelection, 'Demo data')

    def onSearch(self, search: str):
        """Search for data matching the specified text."""
        self.log.info(f'Searching for {search}')
        for idxRow, obj in enumerate(self.data):
            if search.lower() in obj.desc.lower():
                self.log.debug(f'  Found {obj} at {idxRow}')
                self.selectRow(idxRow)
                return
        self.log.info(f'No match for {search}')

    def addColumns(self):
        """Define the table columns."""
        self.log.info('Column config')
        self.addColumn(TableColumn('Nom',           DataDemo.getName,  100))
        self.addColumn(TableColumn('Description',   DataDemo.getDesc,  120))
        self.addColumn(TableColumn('Date',          DataDemo.getAtStr, 160))

class EditorDemo(BaseEditor):
    log = logging.getLogger('EditorDemo')

    def __init__(self, cbkSave=None, colorLabelDef='black'):
        super().__init__(cbkSave, colorLabelDef)

    def onSave(self, evt=None):
        if self.cbkSave:
            self.cbkSave(self.object)

    def createWidgets(self, parent):
        super().createWidgets(parent, 'BaseEditor Demo')
        self.addTextReadOnly('Index', DataDemo.getIdx)
        self.addTextReadOnly('Nom', DataDemo.getName)
        self.widDesc = self.addText('Description', DataDemo.getDesc, 32)
        self.addDateTime('Date', DataDemo.getAt)
        self.createButtons(True, True, True)
        self.enableWidgets(False)
    
    def enableWidgets(self, enabled=True):
        modified = self.hasChanges(self.object)
        super().enableWidgets(enabled)
        self.enableButtons(modified, modified, False)

class ModuleTableDemo(TabModule):
    log = logging.getLogger('ModuleTableDemo')

    def __init__(self, oParent):
        self.nameGen = NameGen(random.randint(0, 42))
        self.table = TableDemo(self.onSelection)
        self.editor = EditorDemo()
        super().__init__(oParent, 'AdvTable')

    def onSelection(self, obj: DataDemo):
        self.log.info(f'Selected {obj}')
        self.editor.setValue(obj)
        self.editor.enableWidgets(obj is not None)

    def onCtxtMenuAction(self):
        sel = self.table.getSelectedRow()
        self.log.info(f'Context menu action {sel}')

    def onModalDialog(self):
        self.log.info('Open modal dialog demo')
        dlg = ModalDialog(self.oParent.window, 'Modal Dialog demo')
        data = self.openModalDialog(dlg)
        self.log.info(f'Dialog closed with result {data}')

    def createWidgets(self):
        self.log.info('Create widgets')
        self.createLeftRightFrames()

        self.table.createWidgets(self.frmLeft, 24)
        self.searchBar = SearchBar(self.table.frmToolBar, 36, self.table.onSearch)
        self.table.addRefreshButton(self.loadData)
        self.table.addContextMenuAction('Details', self.onCtxtMenuAction, None)
        self.table.addContextMenuAction('Preview', self.onCtxtMenuAction, None)

        self.editor.createWidgets(self.frmRight)

        self.btnModalDialog = Button(self.frmRight, "Modal Dialog demo", self.onModalDialog, 'info')
        self.btnModalDialog.pack()

    def loadData(self):
        self.log.info('Load data')
        data = []
        for i in range(32):
            text = self.nameGen.paragraph(3, 5, 9)
            data.append(DataDemo(i, f'DemoData{i:02d}', self.nameGen.generate(), text))
        self.table.loadData(data)
        #self.searchBar.enableWidget(True)

class DataTreeDemo:
    """Demo data with parent and children."""
    log = logging.getLogger('DataTreeDemo')

    def __init__(self, idx: str, idxParent: str, desc: str, depth: int):
        self.idx = idx
        self.idxParent = idxParent
        self.desc = desc
        self.depth = depth
        self.children = []

    def getIdx(self) -> str:
        return self.idx

    def getIdxParent(self) -> str:
        return self.idxParent

    def getDesc(self) -> str:
        return self.desc
    
    def setDesc(self, desc: str):
        self.desc = desc

    def getDepth(self) -> int:
        return self.depth
    
    def addChild(self, child: 'DataTreeDemo'):
        self.children.append(child)
    
    def hasChildren(self) -> bool:
        return len(self.children) > 0

    def __str__(self):
        return f'DataTreeDemo {self.idx}'

class ModuleTreeDemo(TabModule):
    log = logging.getLogger('ModuleTreeDemo')

    def __init__(self, oParent):
        self.tree = BaseTree('BaseTree demo', self.onSelection, self.onRightClick)
        self.editor = AutoEditor('DataTreeDemo', DataTreeDemo)
        self.palette = BlueGoldPalette()
        self.depth = 4
        super().__init__(oParent, 'BaseTree')
        self.data = {}

    def onSelection(self, event=None):
        id = self.tree.getSelectedId()
        self.log.info(f'Selected {id}')
        self.lblStatus.setText(f'Sélectionné {id}')
        self.editor.loadData(self.data[id])

    def onRightClick(self, event, id: str):
        self.log.info(f'Right-clicked {id}')
        self.lblStatus.setText(f'Clic droit {id}')
        self.tree.showContextMenu(event, self.data[id])

    def onContextMenu(self):
        id = self.tree.getSelectedId()
        self.log.info(f'ContextMenu action for {id}')

    def onExpandNode(self):
        id = self.tree.getSelectedId()
        self.log.info(f'ContextMenu action: expand node {id}')
        self.tree.expandNode(id)

    def onSearch(self, query: str):
        self.log.info(f'Searching for {query}')
        for obj in self.data.values():
            if query in obj.getDesc():
                self.tree.setSelection(obj)
                return
        self.log.info(f'No match for {query} in tree')

    def createWidgets(self):
        self.createLeftRightFrames()
        self.tree.createWidgets(self.frmLeft)
        self.tree.addSearchBar(self.onSearch)
        self.tree.addCollapseButton()
        self.tree.addContextMenuAction('Développer', self.onExpandNode, lambda obj: True)
        self.tree.addContextMenuAction('Réduire', self.onContextMenu, lambda obj: True)
        self.lblStatus = Label(self.frmRight, 'Select a node').pack(side='top')

        self.editor.addField('Id', DataTreeDemo.getIdx)
        self.editor.addField('Parent', DataTreeDemo.getIdxParent)
        self.editor.addField('Niveau', DataTreeDemo.getDepth)
        self.editor.addField('Desc', DataTreeDemo.getDesc)
        self.editor.createWidgets(self.frmRight)

    def populate(self, depth: int, parentId: str):
        for i in range(3):
            id = f'{parentId}-{i}' if parentId else str(i)
            desc = f'Level {depth} Item {id}'
            obj = DataTreeDemo(id, parentId, desc, depth)
            self.data[id] = obj
            self.tree.addItem(id, desc, parentId, icon=self.icons[depth-1])
            if depth < self.depth:
                self.populate(depth+1, id)

    def loadData(self):
        timer = Timer()

        # Generate tree color icons from a Palette
        icons = self.palette.generateIconsMargin(self.depth, 16)
        self.icons = [ImageTk.PhotoImage(icon) for icon in icons]

        # Recursively populate the tree
        self.populate(1, None)
        self.tree.setStatus(timer)

class ModuleAdvTreeDemo(TabModule):
    log = logging.getLogger('ModuleAdvTreeDemo')

    def __init__(self, oParent):
        self.tree = AdvTree('AdvTree demo', self.onSelection, self.getIcon)
        self.editor = AutoEditor('DataTreeDemo AutoEditor', DataTreeDemo, self.onSave)
        self.palette = BlueGoldPalette()
        self.factory = IconFactory()
        self.icons = []
        self.depth = 4
        super().__init__(oParent, 'AdvTree')

    def onSelection(self, obj):
        self.log.info(f'Selected {obj}')
        self.lblStatus.setText(f'Sélectionné {obj}')
        self.editor.loadData(obj)

    def onContextMenu(self):
        obj = self.tree.getSelectedObject()
        self.log.info(f'ContextMenu default action for {obj}')

    def onSave(self, obj):
        self.log.info(f'onSave: {obj}')
        self.tree.updateObject(obj)
        self.editor.loadData(obj)

    def getIcon(self, obj: DataTreeDemo) -> ImageTk.PhotoImage:
        return self.icons[obj.getDepth()-1]

    def createWidgets(self):
        self.createLeftRightFrames()
        self.tree.createWidgets(self.frmLeft)
        self.tree.addSearchBar()
        self.tree.addCollapseButton()
        self.lblStatus = Label(self.frmRight, 'Select a node').pack(side='top')

        self.editor.addField('Id', DataTreeDemo.getIdx)
        self.editor.addField('Parent', DataTreeDemo.getIdxParent)
        self.editor.addField('Niveau', DataTreeDemo.getDepth)
        self.editor.addField('Desc', DataTreeDemo.getDesc)
        self.editor.createWidgets(self.frmRight)

    def populate(self, depth: int, parent: DataTreeDemo):
        for i in range(3):
            id = f'{parent.getIdx()}-{i}' if parent else str(i)
            desc = f'Level {depth} Item {id}'
            obj = DataTreeDemo(id, parent.getIdx() if parent else None, desc, depth)
            self.tree.addItem(obj)
            if parent:
                parent.addChild(obj)
            if depth < self.depth:
                self.populate(depth+1, obj)

    def loadData(self):
        timer = Timer()

        # Generate tree color icons from a Palette
        colors = [tuple(self.palette.getColor(i/self.depth)) for i in range(self.depth)]
        self.icons = [self.factory.toTkImage(self.factory.generateSquareIcon(16, 4, rgb)) for rgb in colors]
        #for i in range(self.depth):
        #    rgb = tuple(self.palette.getColor(i/self.depth))
        #    icon = self.factory.toTkImage(self.factory.generateSquareIcon(16, 4, rgb))
        #    self.icons.append(icon)

        # Recursively populate the tree
        self.populate(1, None)
        self.tree.setStatus(timer)

class ModuleCalendarDemo(TabModule):
    log = logging.getLogger('ModuleCalendarDemo')

    def __init__(self, oParent):
        self.selector = MonthYearSelector(self.onSelect)
        self.calendar = CalendarWidget(self.onItemSelection)
        self.lblSelected = None
        super().__init__(oParent, 'CalendarWidget')

    def onSelect(self):
        self.loadData()

    def onItemSelection(self, item=None):
        self.lblSelected.setText(item)

    def loadData(self):
        month = self.selector.getMonth()
        year  = self.selector.getYear()
        self.calendar.loadData(year, month)
        self.addCalendarItem(datetime.date(year, month,  1), 'Calendes')
        self.addCalendarItem(datetime.date(year, month,  8), 'Nones')
        self.addCalendarItem(datetime.date(year, month, 15), 'Ides')

    def addCalendarItem(self, day: datetime.date, name: str):
        obj = DataDemo(0, name, name, name)
        item = CalendarItem(obj, self.onItemSelection)
        self.calendar.addItem(day, item)

    def createWidgets(self):
        self.createLeftRightFrames()
        self.selector.createWidgets(self.frmLeft)
        self.calendar.createWidgets(self.frmLeft)
        self.lblSelected = Label(self.frmLeft, None).pack()

class ModuleIconsDemo(TabModule):
    log = logging.getLogger('ModuleIconsDemo')

    def __init__(self, oParent):
        super().__init__(oParent, 'Icons')
        self.path = f'{Path.home()}/prog/icons'
        self.palette = BlueGoldPalette()
        self.factory = IconFactory()
        self.maxCols = 6
        self.imgs = []

    def onIconClick(self, file: str):
        self.log.info(f'Selected {file}')

    def loadData(self):
        # Palette icons
        nIcons = 8
        icons = self.palette.generateIcons(nIcons, 20)
        self.palimgs = []
        for i, icon in enumerate(icons):
            img = ImageTk.PhotoImage(icon)
            self.palimgs.append(img)
            lbl = ttk.Label(self.frmPaletteIcons, image=img)
            lbl.grid(column=i, row=0, padx=4, pady=4)

        # IconFactory demo
        for i in range(nIcons):
            rgb = tuple(self.palette.getColor(i/nIcons))
            img = self.factory.toTkImage(self.factory.generateSquareIcon(20, 0, rgb))
            self.imgs.append(img)
            lbl = ttk.Label(self.frmFactory, image=img)
            lbl.grid(column=i, row=0, padx=4, pady=4)

        for i in range(nIcons):
            rgb = self.factory.darken(tuple(self.palette.getColor(i/nIcons)))
            img = self.factory.toTkImage(self.factory.generateSquareIcon(20, 0, rgb))
            self.imgs.append(img)
            lbl = ttk.Label(self.frmFactory, image=img)
            lbl.grid(column=i, row=1, padx=4, pady=4)

        # PNG icon loading
        names = ['add', 'cancel', 'filesave', 'refresh', 'new', 'next', 'prev', 'find']
        for i, name in enumerate(names):
            img = self.factory.loadIcon(name)
            imgColor = self.factory.toTkImage(img)
            imgGray  = self.factory.toTkImage(self.factory.toGrayScale(img))
            self.imgs.append(imgColor)
            self.imgs.append(imgGray)
            ttk.Label(self.frmFactory, image=imgColor).grid(column=i, row=2, padx=4, pady=4)
            ttk.Label(self.frmFactory, image=imgGray ).grid(column=i, row=3, padx=4, pady=4)

    def createWidgets(self):
        self.createLeftRightFrames()

        # Init grid display
        row = 0
        col = 0

        # Find icon files
        files = glob.glob(f'{self.path}/*.png')
        files.sort()
        for file in files:
            self.log.debug(f'Adding {file}')
            icon = os.path.basename(file).removesuffix('.png')
            if col == self.maxCols:
                col = 0
                row += 1
            frame = ttk.Frame(self.frmLeft)
            frame.grid(row=row, column=col, pady=12)
            btn = IconButton(frame, icon, file, lambda file=file: self.onIconClick(file), 0, False)
            btn.lbl.grid(column=0, row=0)
            ttk.Label(frame, text=icon).grid(column=0, row=1)
            col += 1

        # Set grid cell sizes
        col_count, row_count = self.frmLeft.grid_size()
        for col in range(col_count):
            self.frmLeft.grid_columnconfigure(col, minsize=64)
        for row in range(1, row_count):
            self.frmLeft.grid_rowconfigure(row, minsize=32)

        # Palette icons
        self.frmPaletteIcons = ttk.LabelFrame(self.frmRight, text='Palette icons')
        self.frmPaletteIcons.pack()

        # IconFactory demo
        self.frmFactory = ttk.LabelFrame(self.frmRight, text='IconFactory demo')
        self.frmFactory.pack(pady=6)


class DateToolsDemoData:
    """Demo data for DateTools methods."""
    log = logging.getLogger('ModuleDateToolsDemo')

    def __init__(self):
        self.start = DateTools.now()

    def getNowTimestamp(self) -> str:
        return f'{DateTools.now():.2f}'

    def getNowStr(self) -> str:
        return DateTools.nowAsString()

    def getNowUtc(self) -> str:
        dtNow = DateTools.timestampToDatetimeUTC(DateTools.now())
        return DateTools.datetimeToStringUTC(dtNow)

    def getMidnight(self) -> str:
        midnight = DateTools.datetimeToMidnight(DateTools.nowDatetime())
        return DateTools.datetimeToString(midnight)

    def getTomorrow(self) -> str:
        tmr = DateTools.addDays(DateTools.now(), 1)
        return DateTools.timestampToString(tmr)

    def getLocalised(self) -> str:
        return DateTools.datetimeToPrettyStringFr(DateTools.nowDatetime())

    def getDayOfYear(self) -> str:
        year = DateTools.nowDatetime().year
        dtYearStart = datetime.datetime(year, 1, 1)
        return str(DateTools.getDaysSince(dtYearStart)+1)

    def getNextDst(self) -> str:
        daysToDst = DateTools.timeUntilNextDSTSwitch()
        return f'In {daysToDst} days'

    def getUptime(self) -> str:
        elapsed = DateTools.now() - self.start
        return f'{elapsed:0.4f}s'
    
class EditorDateTools(BaseEditor):
    log = logging.getLogger('EditorDateTools')

    def __init__(self, cbkSave=None, colorLabelDef='black'):
        super().__init__(cbkSave, colorLabelDef)

    def createWidgets(self, parent):
        super().createWidgets(parent, 'DateTools methods')
        self.addTextReadOnly('Timestamp',   DateToolsDemoData.getNowTimestamp)
        self.addTextReadOnly('Now local',   DateToolsDemoData.getNowStr)
        self.addTextReadOnly('Now UTC',     DateToolsDemoData.getNowUtc)
        self.addTextReadOnly('Midnight',    DateToolsDemoData.getMidnight)
        self.addTextReadOnly('Tomorrow',    DateToolsDemoData.getTomorrow)
        self.addTextReadOnly('Localised',   DateToolsDemoData.getLocalised)
        self.addTextReadOnly('Day of year', DateToolsDemoData.getDayOfYear)
        self.addTextReadOnly('DST switch',  DateToolsDemoData.getNextDst)
        self.addTextReadOnly('Uptime',      DateToolsDemoData.getUptime)

class ModuleDateToolsDemo(TabModule):
    log = logging.getLogger('ModuleDateToolsDemo')

    def __init__(self, oParent):
        self.data = DateToolsDemoData()
        self.editor = EditorDateTools()
        super().__init__(oParent, 'DateTools')
        self.refreshLoop()

    def refreshLoop(self):
        """Refresh the data every second."""
        self.loadData()
        self.schedule(1000, self.refreshLoop)

    def loadData(self):
        self.editor.setValue(self.data)
        self.editor.enableWidgets(True)

    def createWidgets(self):
        self.log.debug('Create widgets')
        self.createLeftRightFrames()
        self.editor.createWidgets(self.frmLeft)
        self.editor.enableWidgets(True)

class ModuleMapDemo(TabModule):
    log = logging.getLogger('ModuleMapDemo')

    def __init__(self, oParent):
        self.map = MapWidget(self.onMapClick)
        self.lblPos = None
        super().__init__(oParent, 'MapWidget')

    def onMapClick(self, pos: LatLon):
        """Map widget left click callback."""
        self.log.info(f'Map click {pos}')
        self.lblPos.setText(pos.toPrettyString())

    def loadData(self):
        self.map.loadData(None)

    def createWidgets(self):
        self.createLeftRightFrames()
        self.map.createWidgets(self.frmLeft, 6, 6)
        self.lblPos = Label(self.frmLeft, 'Cliquer sur la carte pour afficher les coordonnées').pack()

class ModuleGridTableDemo(TabModule):
    log = logging.getLogger('ModuleGridTableDemo')

    def __init__(self, oParent):
        self.nRows = 32
        self.nameGen = NameGen(random.randint(0, 42))
        self.table = GridTable('GridTable Demo', self.onSelection, 532)
        self.autoed = AutoEditor('AutoEditor Demo', DataDemo, self.onSave)
        super().__init__(oParent, 'GridTable')

    def onSelection(self, obj: DataDemo):
        self.log.info(f'Selected {obj}')
        self.autoed.loadData(obj)

    def onUnselect(self):
        self.table.selectObject(None)

    def onSave(self, obj: DataDemo):
        self.log.info(f'Saving {obj} from AutoEditor')
        self.table.updateObject(obj)
        self.autoed.loadData(obj)

    def onCtxtMenuAction(self):
        sel = self.table.getSelectedObject()
        self.log.info(f'Context menu action {sel}')

    def createWidgets(self):
        self.log.info('Create widgets')
        self.createLeftRightFrames()

        self.table.addColumn('Nom', DataDemo.getName)
        self.table.addColumn('Description', DataDemo.getDesc, 120)
        self.table.addColumn('Date', DataDemo.getAtStr)
        self.table.addColumn('Futur', DataDemo.isFuture)
        self.table.addColumn('Score', DataDemo.getScore)
        self.table.createWidgets(self.frmLeft)
        self.table.addSearchBar()
        IconButton(self.table.frmFoot, 'undo', 'Déselectionner', self.onUnselect)
        self.table.addRefreshButton(self.loadData)
        self.table.addContextMenuAction('Montrer les détails', self.onCtxtMenuAction, 
            lambda obj: True)
        self.table.addContextMenuAction('Archiver', self.onCtxtMenuAction, 
            lambda obj: not obj.isFuture())
        self.table.addContextMenuSeparator()
        self.table.addContextMenuAction('Fermer', None, lambda obj: True)

        # AutoEditor
        self.autoed.addField('Index', DataDemo.getIdx)
        self.autoed.addField('Nom', DataDemo.getName)
        self.autoed.addField('Description', DataDemo.getDesc)
        self.autoed.addField('Texte', DataDemo.getText, length=256)
        self.autoed.addField('Date', DataDemo.getDtAt)
        self.autoed.addField('Futur', DataDemo.isFuture)
        self.autoed.addField('Score', DataDemo.getScore, unit='%')
        self.autoed.createWidgets(self.frmRight)

    def loadData(self):
        self.log.info('Load data')
        data = []
        for i in range(self.nRows):
            text = self.nameGen.paragraph(3, 5, 9)
            data.append(DataDemo(i, f'DemoData{i:02d}', self.nameGen.generate(), text))
        self.table.loadData(data)

class ModulePaletteDemo(TabModule):
    log = logging.getLogger('ModulePaletteDemo')

    def __init__(self, oParent):
        super().__init__(oParent, 'Palette')

    def createWidgets(self):
        self.log.info('Loading Palette subclasses')
        self.createLeftRightFrames()

        module = __import__('Palette')
        row = 0
        for name, obj in inspect.getmembers(module):
            isConcrete = name != 'Palette' and name != 'SimplePalette' and name != 'GrayScalePalette'
            if isConcrete and inspect.isclass(obj) and issubclass(obj, Palette):
                self.log.info(f'{name} is a Palette subclass')
                palette = obj()
                self.previewPalette(palette, row)
                row += 1

    def previewPalette(self, palette: Palette, row: int):
        width = 256
        height = 24
        lblName = Label(self.frmLeft, palette.sName)
        lblName.getWdiget().grid(column=0, row=row, sticky='w', pady=4, padx=4)
        canvas = tk.Canvas(self.frmLeft, width=width, height=height)
        canvas.grid(column=1, row=row, sticky='w', pady=4, padx=4)
        for x in range(width):
            color = palette.getColorHex(x/width)
            canvas.create_line(x, 0, x, height, fill=color)

class ModuleAnimationDemo(TabModule):
    log = logging.getLogger('ModuleAnimationDemo')

    def __init__(self, parent):
        super().__init__(parent, 'Animation')
        self.steps = 10
        self.step = 0
        self.progbar = ProgressBar('Animation demo', self.steps)

    def onAnimate(self):
        """Run button animation callback."""
        self.log.info('Running')
        self.progbar.reset()
        self.progbar.show()
        self.refreshLoop()

    def refreshLoop(self):
        """Refresh the data every second."""
        self.step += 1
        if self.step <= self.steps:
            self.progbar.getEstimatedTimeLeft()
            self.schedule(100, self.refreshLoop)
        else:
            self.step = 0
            self.progbar.hide()
        self.progbar.increment()

    def createWidgets(self):
        self.createLeftRightFrames()

        self.frmTask = ttk.Frame(self.frmLeft)
        self.frmTask.pack(fill='x')
        self.btnRun = Button(self.frmTask, 'Run', self.onAnimate)
        self.btnRun.pack()
        self.progbar.createWidgets(self.frmTask, tk.LEFT)

class DataDaily:
    log = logging.getLogger('DataDaily')
    def __init__(self, idx: int, value: int):
        self.idx = idx
        self.value = value
    def getIdx(self) -> int:
        return self.idx
    def getValue(self) -> int:
        return self.value
    def __str__(self):
        return f'DataDaily {self.idx}: {self.value}'

class ModuleBarChartDemo(TabModule):
    log = logging.getLogger('ModuleBarChartDemo')

    def __init__(self, parent):
        self.table = GridTable('Valeurs', self.onSelection, 680)
        self.chart = SimpleBarChart(600, 400, '#4060d0', self.onSelection, self.onHover)
        self.editor = AutoEditor('Valeur sélectionnée', DataDaily)
        self.values = []
        super().__init__(parent, 'BarChart')

    def onSelection(self, obj: DataDaily):
        self.editor.loadData(obj)

    def onHover(self, obj: DataDaily):
        self.lblHover.setText(f'Hover on {obj}')

    def loadData(self):
        for idx in range(31):
            self.values.append(DataDaily(idx+1, random.randint(0, 20)))
        self.table.loadData(self.values)
        self.chart.loadData(self.values)

    def createWidgets(self):
        self.createLeftRightFrames()
        self.table.addColumn('Jour',   DataDaily.getIdx,   80)
        self.table.addColumn('Valeur', DataDaily.getValue, 80)
        self.table.createWidgets(self.frmLeft)

        self.chart.createWidgets(self.frmRight, pady=12)
        self.lblHover = Label(self.frmRight, 'Hover on chart').pack(side='top')
        self.lblHover.setColor('gray')
        self.editor.addField('Jour',   DataDaily.getIdx)
        self.editor.addField('Valeur', DataDaily.getValue)
        self.editor.createWidgets(self.frmRight)

class ModuleTimeChartDemo(TabModule):
    log = logging.getLogger('ModuleTimeChartDemo')

    def __init__(self, parent):
        self.chart = SimpleTimeChart()
        super().__init__(parent, 'TimeChart')

    def loadData(self):
        now = datetime.datetime.now()
        days = pd.date_range(now, now + datetime.timedelta(14), freq='D')
        data = [100.0*random.random() for i in days]
        yerr = [ 10.0*random.random() for i in days]
        df = pd.DataFrame({'date': days, 'val': data, 'yerr': yerr})
        self.chart.loadData(df, 'date', 'val', 'yerr')

    def createWidgets(self):
        self.createLeftRightFrames()
        self.chart.createWidgets(self.frmLeft, pady=6)

class AppDemo(TabsApp):
    """Demo app for base widgets and other common classes."""
    def __init__(self):
        appIcon = f'{Path.home()}/prog/icons/demo.png'
        super().__init__('Demo TabsApp', '1200x800', appIcon)
        ModuleGridTableDemo(self)
        ModuleTableDemo(self)
        ModuleTreeDemo(self)
        ModuleAdvTreeDemo(self)
        ModuleCalendarDemo(self)
        ModuleIconsDemo(self)
        ModulePaletteDemo(self)
        ModuleDateToolsDemo(self)
        ModuleMapDemo(self)
        ModuleAnimationDemo(self)
        ModuleBarChartDemo(self)
        ModuleTimeChartDemo(self)


def main():
    app = AppDemo()
    app.run()

if __name__ == '__main__':
    logging.basicConfig(format="%(levelname)s %(name)s: %(message)s", 
        level=logging.INFO, handlers=[logging.StreamHandler()])
    main()
