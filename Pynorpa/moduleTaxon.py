"""
 Pynorpa Module for displaying and editing taxa.
"""

__author__ = "Nicolas Zwahlen"
__copyright__ = "Copyright 2024 N. Zwahlen"
__version__ = "1.0.0"

import config
import logging
import os
import tkinter as tk
from tkinter import ttk
from tkinter import simpledialog as sd

import BaseWidgets
import imageWidget
from TabsApp import TabsApp, TabModule
from BaseTable import AdvTable, TableColumn
from BaseTree import BaseTree
from taxon import Taxon, TaxonCache, TaxonRank
from pynorpaManager import PynorpaManager
from iNatTaxonDialog import INatTaxonDialog
from uploader import Uploader
from Timer import Timer


class ModuleTaxon(TabModule):
    """Pynorpa Module for taxa."""
    log = logging.getLogger('ModuleTaxon')

    def __init__(self, parent: TabsApp) -> None:
        """Constructor."""
        self.window = parent.window
        self.parent = parent
        super().__init__(parent, 'Taxons', Taxon.__name__)
        self.cache  = None
        self.taxon  = None
        self.manager = PynorpaManager()
        self.uploader = Uploader()
        self.tree   = TaxonTree(self.onSelectTaxon)
        self.editor = TaxonEditor(self.onSaveTaxon, parent)
        self.imageWidget = imageWidget.CaptionImageWidget()
        self.tableSyn = SynonymsTable(None)

    def loadData(self):
        self.cache = TaxonCache()
        self.tree.loadData()
        self.enableWidgets()
        self.tableSyn.setStatus('Synonymes')

    def navigateToObject(self, taxon: Taxon):
        self.tree.setSelection(taxon)

    def onSelectTaxon(self, id: str):
        """Callback for selection of taxon with specified id."""
        taxon = None
        if id is not None:
            taxon = self.cache.findById(int(id))
        self.log.info('Selected %s', taxon)
        self.taxon = taxon

        # Display in widgets
        self.editor.loadData(taxon)
        self.imageWidget.loadThumb(taxon.getTypicalPicture() if taxon else None)
        self.loadSynonyms(self.taxon)
        self.enableWidgets()

    def onSaveTaxon(self, taxon: Taxon):
        self.log.info('Saving %s', taxon)
        isNew = taxon.idx < 0
        self.cache.save(taxon)
        self.editor.loadData(taxon)
        if isNew:
            self.tree.addTaxon(taxon)

    def onAddTaxon(self, evt=None):
        """Create a child of the selected taxon and display it in editor."""
        child = self.cache.createChildTaxon(self.taxon)
        self.log.info('Adding child taxon %s', child)
        self.editor.loadData(child)
        self.editor.txtName.oWidget.focus()
        self.imageWidget.loadThumb(None)

    def onAddTaxonINatDialog(self):
        """Show dialog to add a taxon and its hierarchy using iNaturalist API."""
        dlg = INatTaxonDialog(self.window)
        taxon = self.openModalDialog(dlg)
        if taxon:
            self.tree.loadData()
            self.tree.setSelection(taxon)

    def onCheckTaxonINat(self):
        """Show dialog to check taxon on iNaturalist."""
        if not self.taxon:
            return
        self.openModalDialog(INatTaxonDialog(self.window, self.taxon))

    def onUpload(self):
        """Upload the selected taxon page."""
        canUpload =  self.taxon and (self.uploader.getTaxonPage(self.taxon) is not None)
        if canUpload:
            self.uploader.uploadSingleTaxon(self.taxon)
            self.parent.setStatus(f'Publié {self.taxon.getName()}')

    def onSearch(self, search: str):
        """Search bar callback. Search taxon and select it in tree."""
        if search and len(search) > 2:
            where = f"taxName like '%{search.replace(' ', '% %')}%'"
            ids = self.cache.fetchFromWhere(where)
            if ids and len(ids) > 0:
                taxon = self.cache.findById(ids[0])
                self.log.info('Found %s', taxon)
                self.tree.setSelection(taxon)
                self.enableWidgets()

    def onAddSynonym(self):
        """Add a synonym for the selected taxon."""
        if not self.taxon:
            return
        name = sd.askstring('Synonyme', f'Entrer un synonyme pour {self.taxon.getName()} :')
        if name:
            self.log.info(f'Add {name} as synonym of {self.taxon}')
            self.cache.addSynonym(name, self.taxon)
            self.cache.saveSynonyms()
            self.loadSynonyms(self.taxon)

    def loadSynonyms(self, taxon: Taxon):
        """Display synonyms in table"""
        synonyms = []
        self.tableSyn.objectlabel = 'Synonymes'
        if taxon:
            for name in taxon.getSynonyms():
                synonyms.append(SynonymTaxon(name))
            self.tableSyn.setStatus(f'Synonymes de {taxon.getNameShort()}')
        self.tableSyn.loadData(synonyms)

    def createWidgets(self):
        """Create user widgets."""
        self.createLeftCenterRightFrames()

        # Taxon tree
        self.tree.createWidgets(self.frmLeft)
        self.tree.addContextMenuSeparator()
        self.tree.addContextMenuAction('Vérifier sur iNat', self.onCheckTaxonINat, lambda taxon: True)
        self.tree.addContextMenuAction('Publier sur TF79', self.onUpload, lambda taxon: self.canUpload(taxon))
        self.tree.addContextMenuAction('Ajouter un synonyme', self.onAddSynonym, lambda taxon: taxon.isSpecies())
        self.tree.addContextMenuSeparator()
        self.tree.addContextMenuAction('Fermer', None, lambda taxon: True)

        # Toolbar
        self.btnINat = self.tree.addIconButton('inat', 'Ajouter un taxon avec iNaturalist', self.onAddTaxonINatDialog)
        self.btnAdd = self.tree.addIconButton('add', 'Ajouter un enfant à ce taxon', self.onAddTaxon)
        self.tree.addSearchBar(self.onSearch)
        self.btnReload = self.tree.addIconButton('refresh', 'Recharger les taxons', self.tree.loadData)
        self.tree.addCollapseButton()

        # Editor and image
        self.editor.createWidgets(self.frmCenter)
        self.imageWidget.createWidgets(self.frmCenter)
        self.editor.loadData(None)

        # Synonyms table
        self.frmSynonyms = ttk.Frame(self.frmRight)
        self.tableSyn.createWidgets(self.frmSynonyms, 4)
        self.btnAddSyn = BaseWidgets.Button(self.tableSyn.frmToolBar, 'Ajouter', self.onAddSynonym, 'add').pack()

    def canUpload(self, taxon: Taxon) -> bool:
        """Check if the selected taxon's page can be uploaded."""
        if not taxon:
            return False
        return self.uploader.getTaxonPage(taxon) is not None

    def enableWidgets(self):
        """Enable or disable the buttons."""
        canAdd       = (self.taxon and not self.taxon.isSpecies())
        showSynonyms = (self.taxon and len(self.taxon.getSynonyms()) > 0)
        self.btnAdd.enableWidget(canAdd)
        if showSynonyms:
            self.frmSynonyms.pack()
        else:
            self.frmSynonyms.pack_forget()

class TaxonTree(BaseTree):
    """Subclass of BaseTree displaying taxa."""
    log = logging.getLogger('TaxonTree')

    def __init__(self, cbkSelectItem):
        super().__init__('Taxons', self.onSelectEvent, self.cbkRightClick)
        self.cbkSelectItem = cbkSelectItem
        self.cache = None
        self.taxonIcons = {}

    def addTaxon(self, taxon: Taxon):
        """Adds a taxon and its children to the tree."""
        parentId = None
        if taxon.getIdxParent() is not None:
            parentId = str(taxon.getIdxParent())

        # tag = f'taxon-rank{taxon.getRank().value}'
        icon = self.taxonIcons[taxon.getRank().value]
        text = f' {taxon.getName()}'
        if len(taxon.getChildren()) > 0:
            text += f' ({len(taxon.getChildren())})'
        self.addItem(str(taxon.getIdx()), text, parentId, None, icon)
        for child in taxon.getChildren():
            self.addTaxon(child)

    def createWidgets(self, parent: tk.Frame):
        super().createWidgets(parent)
        for rank in TaxonRank:
            iconFile = f'{config.dirPicsBase}resources/rank{rank.value}.png'
            icon = None
            if os.path.exists(iconFile):
                self.log.debug(f'Loaded icon file for rank {rank.value}: {iconFile}')
                icon = tk.PhotoImage(file=iconFile)
            self.taxonIcons[rank.value] = icon
        self.addContextMenuAction('Tout développer', self.onExpandNode, lambda taxon: taxon.hasChildren())

    def loadData(self):
        timer = Timer()
        if not self.cache:
            self.cache = TaxonCache()
        self.clear()
        for tax in self.cache.getTopLevelTaxa():
            self.addTaxon(tax)
        self.setStatus(timer)
        self.log.info(f'Reloaded with {self.size()} taxa')
        self.log.info(f'Cache has {self.cache.size()} taxa')

    def onSelectEvent(self, event):
        self.cbkSelectItem(self.getSelectedId())

    def cbkRightClick(self, event, id: str):
        self.log.info(f'Right-clicked {id}')
        self.showContextMenu(event, self.cache.findById(int(id)))

    def onExpandNode(self):
        id = self.getSelectedId()
        self.log.info(f'Expanding node {id}')
        self.expandNode(id)

    def setSelection(self, taxon: Taxon):
        """Set the tree selection to the specified taxon."""
        if taxon:
            iid = str(taxon.getIdx())
            self.tree.see(iid)
            self.tree.focus(iid)
            self.tree.selection_set(iid)

class TaxonEditor(BaseWidgets.BaseEditor):
    """A widget for editing Pynorpa taxa."""
    log = logging.getLogger('TaxonEditor')

    def __init__(self, cbkSave, app: TabsApp):
        """Constructor with save callback."""
        super().__init__(cbkSave, '#62564f')
        self.app = app
        self.manager = PynorpaManager()
        self.taxon = None

    def loadData(self, taxon: Taxon):
        """Display the specified object in this editor."""
        self.taxon = taxon
        self.setValue(taxon)

    def onSave(self, evt=None):
        """Save changes to the edited object."""
        self.taxon.setName(self.txtName.getValue())
        self.taxon.setNameFr(self.txtNameFr.getValue())
        self.taxon.setOrder(self.intOrder.getValue())
        self.taxon.setTypical(self.chkTypical.getValue())

        # Fill fr name from latin name if empty
        if not self.taxon.nameFr:
            self.taxon.nameFr = self.taxon.name

        self.cbkSave(self.taxon)

    def onCancel(self):
        """Cancel changes to the edited object."""
        self.loadData(self.taxon)

    def onDelete(self):
        """Delete the edited object."""
        self.manager.deleteTaxon(self.taxon, False)
        self.loadData(None)

    def onNavigateToPicture(self):
        if self.taxon:
            target = self.taxon.getTypicalPicture()
            self.log.info(f'Navigating to {target}')
            self.app.navigateToObject(target)

    def createWidgets(self, parent: tk.Frame):
        """Add the editor widgets to the parent widget."""
        super().createWidgets(parent, 'Propriétés du taxon')

        # Taxon attributes
        self.txtName     = self.addText('Nom latin',      Taxon.getName)
        self.txtNameFr   = self.addText('Nom français',   Taxon.getNameFr)
        self.txtRank     = self.addTextReadOnly('Rang',   Taxon.getRankFr)
        self.intOrder    = self.addIntInput('Ordre',      Taxon.getOrder)
        self.txtParent   = self.addTextReadOnly('Parent', Taxon.getParentName)
        self.chkTypical  = self.addCheckBox('Taxon type', Taxon.getTypical, 'Taxon type du parent')
        self.navPictures = self.addNavigationLabel('Photos', Taxon.countAllPictures, self.onNavigateToPicture)

        # Buttons: save, cancel, delete
        self.createButtons(True, True, True)
        self.enableWidgets()

    def enableWidgets(self, evt=None):
        """Enable our internal widgets."""
        editing   = self.taxon is not None
        modified  = self.hasChanges(self.taxon)
        deletable = self.manager.canDeleteTaxon(self.taxon)
        super().enableWidgets(editing)
        self.enableButtons(modified, modified, deletable)

    def __str__(self) -> str:
        return f'TaxonEditor for {self.taxon}'

class SynonymTaxon:
    def __init__(self, name):
        self.name = name

    def getName(self):
        return self.name

class SynonymsTable(AdvTable):
    """Class SynonymsTable"""
    log = logging.getLogger("SynonymsTable")

    def __init__(self, cbkSelect):
        """Constructor."""
        super().__init__(cbkSelect, "Synonymes", 4)

    def addColumns(self):
        """Define the table columns."""
        self.addColumn(TableColumn('Synonyme', SynonymTaxon.getName, 240))

    def loadData(self, data: list[SynonymTaxon]):
        """Display the specified objects in this table."""
        self.clear()
        self.data = data
        self.addRows(data)

    def __str__(self):
        return 'SynonymsTable'