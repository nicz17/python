"""
Superclass for tree widget, using a Ttk Treeview.
"""

__author__ = "Nicolas Zwahlen"
__copyright__ = "Copyright 2024 N. Zwahlen"
__version__ = "1.0.0"

import logging
import tkinter as tk
from tkinter import ttk
from Timer import Timer
from BaseWidgets import ContextMenu, IconButton, SearchBar


class BaseTree():
    """A tree widget."""
    log = logging.getLogger('BaseTree')

    def __init__(self, title: str, cbkSelection, cbkRightClick=None):
        """Constructor with item selection callback."""
        self.log.info(f'Constructor for {title}')
        self.title = title
        self.cbkSelection = cbkSelection
        self.cbkRightClick = cbkRightClick
        self.nItems = 0
        self.ctxtmenu = None

    def onRightClick(self, event=None):
        iid = self.tree.identify_row(event.y)
        self.log.debug(f'Right-click {event} {iid}')
        if self.cbkRightClick and iid:
            self.tree.focus(iid)
            self.tree.selection_set(iid)
            self.cbkRightClick(event, iid)
        elif self.cbkRightClick and self.ctxtmenu:
            # Close ContextMenu if shown
            self.ctxtmenu.hide()

    def createWidgets(self, parent: tk.Frame, height=32):
        """Create user widgets."""

        # Styles
        style = ttk.Style()
        style.configure('Count.TLabel', foreground='grey')
        style.configure("Bold.TLabel",  font=("Helvetica", 11, "bold"))

        # Frames
        self.frmMain = ttk.Frame(parent)
        self.frmMain.pack(pady=5, anchor=tk.W)
        self.frmHead = ttk.Frame(self.frmMain)
        self.frmHead.grid(column=0, row=0, sticky='we')

        # Title bar
        self.lblTitle = ttk.Label(self.frmHead, text=self.title, justify="left", style="Bold.TLabel")
        self.lblTitle.pack(side='left')
        self.lblCount = ttk.Label(self.frmHead, justify="right", style='Count.TLabel')
        self.lblCount.pack(side='right')

        # Tree
        self.tree = ttk.Treeview(self.frmMain, show='tree', height=height)
        self.tree.column('#0', width=535)
        self.tree.bind('<<TreeviewSelect>>', self.cbkSelection)
        self.tree.bind('<Button-3>', self.onRightClick)
        self.tree.grid(column=0, row=1, sticky='we')

        # Toolbar
        self.frmToolbar = ttk.Frame(self.frmMain)
        self.frmToolbar.grid(column=0, row=2, sticky='we')

    def addItem(self, id: str, text: str, parentId: str, tag=None, icon=None):
        """Add an item to the tree, possibly as a child."""
        if parentId is None:
            parentId = ""
        elif not self.tree.exists(parentId):
            self.log.error('Could not find parent item %s, aborting', parentId)
            return None
        tags = []
        if tag:
            tags.append(tag)
        if icon:
            iid = self.tree.insert(parentId, tk.END, text=text, iid=id, image=icon)
        else:
            iid = self.tree.insert(parentId, tk.END, text=text, iid=id, tags=tags)
        #self.log.info('Added item %s %s', iid, text)
        self.nItems += 1
        return iid

    def addTestItems(self):
        """Add test data to the tree."""
        self.log.info('Adding test items to tree')
        id = self.addItem('EU', 'Europe', None)
        self.addItem('FR', 'France', id)
        self.addItem('IT', 'Italie', id)
        id = self.addItem('AFR', 'Africa', None)
        self.addItem('BF', 'Burkina Faso', id)
        self.addItem('PN', 'Pole Nord', 'nrdpl')

    def getSelectedId(self) -> str:
        """Get first selected item id, or None if no selection."""
        sel = self.tree.selection()
        if len(sel) > 0:
            return sel[0]
        return None

    def getSelectedRow(self) -> int:
        """Get the selected row index."""
        sel = self.tree.focus()
        if len(sel) == 0:
            return None
        else:
            return int(sel)

    def setSelection(self, obj):
        """Set the tree selection to the specified object."""
        if obj:
            iid = str(obj.getIdx())
            self.tree.see(iid)
            self.tree.focus(iid)
            self.tree.selection_set(iid)

    def setStatus(self, timer: Timer):
        """Set the status label with tem count and load time."""
        status = f'{self.size()} | {timer.getElapsed()}'
        self.lblCount.config(text=status)
        
    def size(self):
        """Returns the number of items in the tree."""
        return self.nItems
        
    def clear(self):
        """Clears the tree contents."""
        self.tree.delete(*self.tree.get_children())
        self.nItems = 0
        
    def expandNode(self, iid):
        self.tree.item(iid, open=True)  # open parent
        for child in self.tree.get_children(iid):
            self.expandNode(child)    # recursively open children

    def closeAll(self):
        """Close all tree nodes."""
        for node in self.tree.get_children():
            self.tree.item(node, open=False)

    def addSearchBar(self, cbkSearch):
        """Add a search bar."""
        self.searchBar = SearchBar(self.frmToolbar, None, cbkSearch)

    def addCollapseButton(self):
        self.btnCollapse = self.addIconButton('undo', 'Tout fermer', self.closeAll)

    def addIconButton(self, icon: str, tooltip: str, cmd) -> IconButton:
        """Add an icon button to this tree's toolbar and return it."""
        return IconButton(self.frmToolbar, icon, tooltip, cmd, 6)

    def addContextMenuAction(self, label: str, cmdExecute, cbkEnable):
        if self.ctxtmenu is None:
            self.ctxtmenu = ContextMenu(self.frmMain.winfo_toplevel(), f'BaseTree {self.title}')
        self.ctxtmenu.addAction(label, cmdExecute, cbkEnable)

    def addContextMenuSeparator(self):
        if self.ctxtmenu:
            self.ctxtmenu.addSeparator()

    def showContextMenu(self, event, obj):
        """Shows the contextual menu."""
        self.log.info(f'Show context menu for {obj}')
        if obj is not None:
            self.ctxtmenu.show(event.x_root, event.y_root, obj)


class AdvTree():
    """An improved tree widget."""
    log = logging.getLogger('AdvTree')

    def __init__(self, title: str, cbkSelection, cbkIcon):
        """Constructor with item selection callback."""
        self.log.info(f'Constructor for {title}')
        self.title = title
        self.cbkSelection = cbkSelection
        self.cbkIcon = cbkIcon
        self.data = {}
        self.ctxtmenu = None

    def addItem(self, obj):
        """Add an item to the tree."""
        if not obj:
            return
        
        # Get object id and text
        idx  = obj.getIdx()
        text = obj.getDesc()
        self.log.debug(f'Add item {idx}: {text}')
        
        # Get possible parent item
        parentId = obj.getIdxParent()
        if parentId is None:
            parentId = ""
        elif not self.tree.exists(parentId):
            self.log.error('Could not find parent item %s, aborting', parentId)
            return
        
        # Get possible object icon
        icon = self.cbkIcon(obj) if self.cbkIcon else None
        if icon:
            self.tree.insert(parentId, tk.END, text=text, iid=idx, image=icon)
        else:
            self.tree.insert(parentId, tk.END, text=text, iid=idx)

        # Add object to own data tree
        self.data[idx] = obj

    def setStatus(self, timer: Timer):
        """Set the status label with tem count and load time."""
        status = f'{self.size()} | {timer.getElapsed()}'
        self.lblCount.config(text=status)

    def setSelection(self, obj):
        """Set the tree selection to the specified object."""
        if obj:
            idx = obj.getIdx()
            self.tree.see(idx)
            self.tree.focus(idx)
            self.tree.selection_set(idx)

    def getSelectedId(self) -> str:
        """Get first selected item id, or None if no selection."""
        sel = self.tree.selection()
        if len(sel) > 0:
            return sel[0]
        return None
    
    def getSelectedObject(self):
        """Get first selected object, or None if no selection."""
        id = self.getSelectedId()
        if id:
            return self.data[id]
        return None

    def updateObject(self, obj):
        """Update the displayed text of the specified object."""
        if not obj:
            return
        idx = obj.getIdx()
        if not self.tree.exists(idx):
            self.log.error(f'Could not find item to update: {obj}')
        else:
            self.tree.item(idx, text=obj.getDesc())
    
    def size(self) -> int:
        """Returns the number of items in the tree."""
        return len(self.data)

    def countChildren(self, obj) -> int:
        """Counts the children of the specified node."""
        if not obj:
            return None
        return len(self.tree.get_children(obj.getIdx()))
    
    def hasChildren(self, obj) -> bool:
        """Checks if the specified node has children."""
        if not obj:
            return False
        return self.countChildren(obj) > 0

    def onSelection(self, event=None):
        """Mouse selection handler"""
        obj = self.getSelectedObject()
        if obj and self.cbkSelection:
            self.cbkSelection(obj)

    def onLeftClick(self, event=None):
        """Mouse left-click handler"""
        # Just to close the ContextMenu.
        # Left-click node selection is done in onSelection.
        self.ctxtmenu.hide()

    def onRightClick(self, event=None):
        """Mouse right-click handler"""
        id = self.tree.identify_row(event.y)
        if id:
            obj = self.data[id]
            self.log.info(f'Right-click {event}: {obj}')
            self.tree.focus(id)
            self.tree.selection_set(id)
            self.showContextMenu(event, obj)
        else:
            # Close ContextMenu if shown
            self.ctxtmenu.hide()

    def onSearch(self, query: str):
        self.log.info(f'Searching for {query}')
        for obj in self.data.values():
            if query.lower() in obj.getDesc().lower():
                self.setSelection(obj)
                return
        self.log.info(f'No match for {query}')
        
    def clear(self):
        """Clears the tree contents."""
        self.tree.delete(*self.tree.get_children())
        self.data = {}
        
    def collapseNode(self, idx=None):
        if idx is None:
            idx = self.getSelectedId()
        self.tree.item(idx, open=False)  # close node
        for child in self.tree.get_children(idx):
            self.collapseNode(child)    # recursively close children
        
    def expandNode(self, idx=None):
        if idx is None:
            idx = self.getSelectedId()
        self.tree.item(idx, open=True)  # open parent
        for child in self.tree.get_children(idx):
            self.expandNode(child)    # recursively open children

    def closeAll(self):
        """Close all tree nodes."""
        for node in self.tree.get_children():
            self.tree.item(node, open=False)

    def addSearchBar(self):
        """Add a search bar."""
        self.searchBar = SearchBar(self.frmToolbar, None, self.onSearch)

    def addCollapseButton(self):
        self.btnCollapse = self.addIconButton('undo', 'Tout fermer', self.closeAll)

    def addIconButton(self, icon: str, tooltip: str, cmd) -> IconButton:
        """Add an icon button to this tree's toolbar and return it."""
        return IconButton(self.frmToolbar, icon, tooltip, cmd, 6)

    def addContextMenuAction(self, label: str, cmdExecute, cbkEnable):
        self.ctxtmenu.addAction(label, cmdExecute, cbkEnable)

    def addContextMenuSeparator(self):
        self.ctxtmenu.addSeparator()

    def showContextMenu(self, event, obj):
        """Shows the contextual menu."""
        self.log.info(f'Show context menu for {obj}')
        if obj is not None:
            self.ctxtmenu.show(event.x_root, event.y_root, obj)

    def createWidgets(self, parent: tk.Frame, height=32):
        """Create user widgets."""

        # Styles
        style = ttk.Style()
        style.configure('Count.TLabel', foreground='grey')
        style.configure("Bold.TLabel",  font=("Helvetica", 11, "bold"))

        # Frames
        self.frmMain = ttk.Frame(parent)
        self.frmMain.pack(pady=5, anchor=tk.W)
        self.frmHead = ttk.Frame(self.frmMain)
        self.frmHead.grid(column=0, row=0, sticky='we')

        # Title bar
        self.lblTitle = ttk.Label(self.frmHead, text=self.title, justify="left", style="Bold.TLabel")
        self.lblTitle.pack(side='left')
        self.lblCount = ttk.Label(self.frmHead, justify="right", style='Count.TLabel')
        self.lblCount.pack(side='right')

        # Tree
        self.tree = ttk.Treeview(self.frmMain, show='tree', height=height)
        self.tree.column('#0', width=535)
        self.tree.bind('<<TreeviewSelect>>', self.onSelection)
        self.tree.bind('<Button-1>', self.onLeftClick)
        self.tree.bind('<Button-3>', self.onRightClick)
        self.tree.grid(column=0, row=1, sticky='we')

        # Toolbar
        self.frmToolbar = ttk.Frame(self.frmMain)
        self.frmToolbar.grid(column=0, row=2, sticky='we')

        # ContextMenu
        self.ctxtmenu = ContextMenu(self.frmMain.winfo_toplevel(), f'BaseTree {self.title}')
        self.addContextMenuAction('Tout développer', self.expandNode, self.hasChildren)
        self.addContextMenuAction('Tout réduire',  self.collapseNode, self.hasChildren)

    def __str__(self):
        return f'AdvTree {self.title}'
