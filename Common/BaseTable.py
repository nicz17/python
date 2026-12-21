"""
Superclass for table widget, using a Ttk Treeview.
"""

__author__ = "Nicolas Zwahlen"
__copyright__ = "Copyright 2024 N. Zwahlen"
__version__ = "1.0.0"

import logging
import tkinter as tk
from tkinter import ttk
from BaseWidgets import IconButton, ContextMenu
from Timer import Timer


class BaseTable():
    """A table widget."""
    log = logging.getLogger(__name__)

    def __init__(self, cbkSelectRow, objectLabel = 'rows'):
        """Constructor with row selection callback."""
        self.log.info('Constructor')
        self.cbkSelectRow = cbkSelectRow
        self.objectlabel = objectLabel
        self.data = []
        self.nRows = 0

    def onRowSelection(self, event = None):
        """Row selection callback."""
        idxRow = self.getSelectedRow()
        if self.cbkSelectRow:
            self.cbkSelectRow(self.data[idxRow] if idxRow is not None else None)
        
    def createWidgets(self, parent: ttk.Frame, columns):
        """Create user widgets."""
        self.tree = ttk.Treeview(parent, height=36)
        self.tree['columns'] = columns

        # Define columns
        self.tree.column('#0', width=0, stretch=tk.NO)
        for sColName in columns:
            self.tree.column(sColName, anchor=tk.W)

        # Define headings
        self.tree.heading('#0', text='', anchor=tk.W)
        for sColName in columns:
            self.tree.heading(sColName, text=sColName, anchor=tk.W)

        self.tree.bind('<<TreeviewSelect>>', self.onRowSelection)
        self.tree.pack(pady=5, anchor=tk.W)

        # Status and toolbar frame
        self.frmToolBar = ttk.Frame(parent, relief=tk.RAISED)
        self.frmToolBar.pack(fill=tk.X, side=tk.TOP)
        self.lblStatus = ttk.Label(master=self.frmToolBar)
        self.lblStatus.pack(fill=tk.X, side=tk.LEFT) 

    def addRow(self, rowData):
        """Add a row to this table."""
        idx = self.nRows
        self.tree.insert(parent='', index='end', iid=idx, text='', values=rowData)
        self.nRows += 1
        #self.setStatus(f'{self.nRows} {self.objectlabel}')

    def getSelectedRow(self) -> int:
        """Get the selected row index."""
        sel = self.tree.focus()
        #self.log.info('Table selection: %s', sel)
        if len(sel) == 0:
            return None
        else:
            return int(sel)
        
    def setStatus(self, text: str):
        """Set the status label message."""
        if text is None:
            text = ''
        self.lblStatus.configure(text=text)
        
    def clear(self):
        """Clears the tree contents."""
        self.tree.delete(*self.tree.get_children())
        self.nRows = 0
        self.setStatus(self.objectlabel)

    def __str__(self) -> str:
        return f'BaseTable for {self.objectlabel}'

class TableColumn():
    """A table column."""
    log = logging.getLogger('TableColumn')

    def __init__(self, label: str, mtdGetter, width=100):
        """Constructor with label, getter method, and width in pixels."""
        self.label = label
        self.mtdGetter = mtdGetter
        self.width = width
    
class TableWithColumns(BaseTable):
    """A table configured with columns."""
    log = logging.getLogger('TableWithColumns')

    def __init__(self, cbkSelectRow, objectLabel = 'rows'):
        super().__init__(cbkSelectRow, objectLabel)
        self.columns = []

    def addColumn(self, column: TableColumn):
        """Add a column definition to this table."""
        self.columns.append(column)

    def getColumns(self) -> list[TableColumn]:
        """Get all columns of this table."""
        return self.columns
        
    def createWidgets(self, parent: tk.Frame, height=40):
        """Create user widgets."""

        # Scrolling frame
        frmScroll = ttk.Frame(parent)
        frmScroll.pack(pady=5, anchor=tk.W)

        # Treeview
        self.tree = ttk.Treeview(frmScroll, height=height)
        self.tree['columns'] = [col.label for col in self.getColumns()]
        self.tree.bind('<<TreeviewSelect>>', self.onRowSelection)
        
        # Scroll bar
        self.scrollbar = ttk.Scrollbar(frmScroll, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand = self.scrollbar.set)

        # Define columns
        self.tree.column('#0', width=0, stretch=tk.NO)
        for col in self.getColumns():
            self.tree.column(col.label, width=col.width, anchor=tk.W)

        # Define headings
        self.tree.heading('#0', text='', anchor=tk.W)
        for col in self.getColumns():
            self.tree.heading(col.label, text=col.label, anchor=tk.W)

        # Pack
        self.tree.pack(side=tk.LEFT)
        self.scrollbar.pack(side=tk.LEFT, fill=tk.Y)

        # Status and toolbar frame
        self.frmToolBar = ttk.Frame(parent)
        self.frmToolBar.pack(fill=tk.X, anchor=tk.W)
        self.lblStatus = ttk.Label(master=self.frmToolBar)
        self.lblStatus.pack(fill=tk.X, side=tk.LEFT) 

    def addRows(self, data):
        """Add one table row for each object in data."""
        for object in data:
            self.addObject(object)
        self.setStatus(self.objectlabel)

    def addObject(self, object):
        """Add a single object as a table row."""
        rowdata = []
        for col in self.getColumns():
            rowdata.append(col.mtdGetter(object))
        self.addRow(rowdata)

    def updateObject(self, object):
        """Update the selected row with the specified object."""
        #tree.item(iid, values=(new, values, here))
        iid = self.getSelectedRow()
        self.log.info(f'Will update row {iid}')
        rowdata = []
        for col in self.getColumns():
            rowdata.append(col.mtdGetter(object))
        self.tree.item(iid, values=rowdata)

    def selectRow(self, idxRow):
        """Set the selection at the specified row."""
        if idxRow is not None and int(idxRow) >= 0:
            self.tree.see(idxRow)
            self.tree.focus(idxRow)
            self.tree.selection_set(idxRow)

    def selectByIdx(self, idx):
        """Set selection by object index (not row number)."""
        self.log.info(f'Selecting object with idx {idx}')
        for idxRow, obj in enumerate(self.data):
            if obj.getIdx() == idx:
                self.selectRow(idxRow)
                return
        self.log.info(f'Could not find row with idx {idx}')

        
class AdvTable(TableWithColumns):
    """Table with title, scrollbar and toolbar."""
    log = logging.getLogger('AdvTable')

    def __init__(self, cbkSelectRow, objectLabel='rows', pady=4):
        self.pady = pady
        self.ctxtmenu = None
        super().__init__(cbkSelectRow, objectLabel)
        self.addColumns()

    def addColumns(self):
        """Define the table columns."""
        pass

    def addRefreshButton(self, cbkRefresh):
        """Add an icon button to refresh table contents."""
        self.btnRefresh = IconButton(self.frmToolBar, 'refresh', 'Recharger la table', cbkRefresh, 6)

    # def addContextMenu(self, window: tk.Tk):
    #     """Add a contextual menu to this table."""
    #     self.contextMenu = tk.Menu(window, tearoff=0)
    #     self.tree.bind("<Button-3>", self.showContextMenu)

    # def addContextMenuAction(self, label: str, cmd):
    #     """Add a contextual menu action to this table."""
    #     if self.contextMenu:
    #         self.contextMenu.add_command(label=label, command=cmd)
    #     else:
    #         self.log.error(f'No context menu for adding action {label}')

    # def showContextMenu(self, event):
    #     """Shows the contextual menu if there is a selection."""
    #     if self.getSelectedRow() is not None:
    #         #self.contextMenu.post(event.x_root, event.y_root)
    #         self.contextMenu.tk_popup(event.x_root, event.y_root)

    def addContextMenuAction(self, label: str, cmdExecute, cbkEnable):
        if self.ctxtmenu is None:
            self.ctxtmenu = ContextMenu(self.tree.winfo_toplevel(), f'AdvTable {self.objectlabel}')
            self.tree.bind("<Button-3>", self.showContextMenu)
        self.ctxtmenu.addAction(label, cmdExecute, cbkEnable)

    def addContextMenuSeparator(self):
        if self.ctxtmenu:
            self.ctxtmenu.addSeparator()

    def showContextMenu(self, event):
        """Shows the contextual menu if there is a selection."""
        idxRow = self.tree.identify_row(event.y)
        self.log.debug(f'Right-click on {idxRow}')
        self.selectRow(idxRow)
        selobj = self.data[int(idxRow)] if idxRow else None
        if selobj:
            self.log.info(f'Show context menu for {selobj}')
            self.ctxtmenu.show(event.x_root, event.y_root, selobj)

    def loadData(self, rows):
        """Display the specified rows in this table."""
        self.log.info(f'Loading {len(rows)} data rows')
        self.clear()
        self.data = rows
        self.addRows(rows)
        
    def setStatus(self, text: str):
        """Set the title bar text."""
        self.objectlabel = text
        self.lblTitle.configure(text=text)
        self.setCount(None)

    def setCount(self, timer: Timer):
        """Set the row count and timing info."""
        timing = '' if timer is None else f' | {timer.getElapsed()}'
        self.lblCount.config(text=f'{self.nRows}{timing}')

    def onLeftClick(self, event=None):
        """Mouse left-click handler."""
        # Just to close the ContextMenu.
        # Left-click node selection is done in onRowSelection.
        if self.ctxtmenu:
            self.ctxtmenu.hide()

    def createWidgets(self, parent: tk.Frame, height=40):
        """Create user widgets."""
        if parent is None:
            self.log.error(f'Cannot create widgets: no parent frame!')
            return

        # Styles
        style = ttk.Style()
        style.configure('Count.TLabel', foreground='grey')
        style.configure("Bold.TLabel",  font=("Helvetica", 11, "bold"))

        # Title bar
        self.frmHead = ttk.Frame(parent)
        self.frmHead.pack(fill=tk.X, side=tk.TOP, pady=(self.pady, 0))
        self.lblTitle = ttk.Label(self.frmHead, text=self.objectlabel, justify="left", style="Bold.TLabel")
        self.lblTitle.pack(side='left')
        self.lblCount = ttk.Label(self.frmHead, justify="right", style='Count.TLabel')
        self.lblCount.pack(side='right')
        # self.lblTitle = ttk.Label(master=parent, text=f'Table for {self.objectlabel}', 
        #                           #background='#ece8e4', 
        #                           borderwidth=1, relief="groove")
        # self.lblTitle.pack(fill=tk.X, side=tk.TOP, pady=(self.pady, 0))

        # Scrolling frame
        frmScroll = ttk.Frame(parent)
        frmScroll.pack(pady=0, anchor=tk.W)

        # Treeview
        self.tree = ttk.Treeview(frmScroll, height=height)
        self.tree['columns'] = [col.label for col in self.getColumns()]
        self.tree.bind('<<TreeviewSelect>>', self.onRowSelection)
        self.tree.bind('<Button-1>', self.onLeftClick)
        
        # Scroll bar
        self.scrollbar = ttk.Scrollbar(frmScroll, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand = self.scrollbar.set)

        # Define columns
        self.tree.column('#0', width=0, stretch=tk.NO)
        for col in self.getColumns():
            self.tree.column(col.label, width=col.width, anchor=tk.W)

        # Define headings
        self.tree.heading('#0', text='', anchor=tk.W)
        for col in self.getColumns():
            self.tree.heading(col.label, text=col.label, anchor=tk.W)

        # Pack
        self.tree.pack(side=tk.LEFT)
        self.scrollbar.pack(side=tk.LEFT, fill=tk.Y)

        # Toolbar frame
        self.frmToolBar = ttk.Frame(parent)
        self.frmToolBar.pack(fill=tk.X, anchor=tk.W)