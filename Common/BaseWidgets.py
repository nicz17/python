"""
A collection of simple Tk widgets.
"""

__author__ = "Nicolas Zwahlen"
__copyright__ = "Copyright 2024 N. Zwahlen"
__version__ = "1.0.0"

import datetime
import logging
import tkinter as tk
from tkinter import ttk

import DateTools
import TextTools
from iconFactory import IconFactory
from Palette import GreenRedPalette
from Timer import Timer

        
def enableWidget(widget: tk.Widget, enabled: bool):
    """Enable the specified tk widget if enabled is true."""
    if widget:
        widget['state'] = tk.NORMAL if enabled else tk.DISABLED

class Button():
    """A button with label, optional icon and tooltip."""
    log = logging.getLogger('Button')

    def __init__(self, parent: ttk.Frame, label: str, cmd, iconName=None, tooltip=None):
        self.log.debug('Constructor %s %s', label, iconName)
        self.factory = IconFactory()
        self.icon = self.getIcon(iconName)
        if self.icon and label:
            self.log.debug('Button with icon for %s %s', label, iconName)
            self.btn = ttk.Button(parent, text=label, image=self.icon, compound=tk.LEFT, command=cmd)
        elif self.icon:
            self.btn = ttk.Button(parent, image=self.icon, command=cmd)
        else:
            self.btn = ttk.Button(parent, text=label, command=cmd)

        self.tooltip = None
        if tooltip:
            self.tooltip = ToolTip(self.btn, tooltip)

    def pack(self, pady=3, side=tk.LEFT) -> 'Button':
        self.btn.pack(side=tk.LEFT, padx=3, pady=pady)
        return self

    def grid(self, row: int, col: int) -> 'Button':
        self.btn.grid(row=row, column=col, padx=3, sticky='w')
        return self

    def getIcon(self, iconName: str) -> tk.PhotoImage:
        return self.factory.toTkImage(self.factory.loadIcon(iconName))
    
    def setLabel(self, label: str):
        """Change the button label."""
        self.btn.configure(text=label)
    
    def setIcon(self, iconName: str):
        """Change the button icon."""
        self.icon = self.getIcon(iconName)
        self.btn.configure(image=self.icon)
    
    def enableWidget(self, enabled: bool):
        self.btn['state'] = tk.NORMAL if enabled else tk.DISABLED


class IconButton():
    """A button only displaying an icon."""
    log = logging.getLogger("IconButton")

    def __init__(self, parent, icon: str, tooltip: str, cmd, pady=0, pack=True):
        """Constructor."""
        self.factory = IconFactory()
        self.iconName = icon
        self.iconImg  = None
        self.iconGray = None
        self.tooltip = tooltip
        self.enabled = True
        self.cmd = cmd
        self.setIcon(icon)
        self.lbl = ttk.Label(parent, image=self.iconImg)
        if pack:
            self.lbl.pack(side=tk.LEFT, pady=pady)
        self.lbl.bind("<Button-1>", self.onClick)
        if tooltip:
            self.tt = ToolTip(self.lbl, tooltip)
    
    def setIcon(self, iconName: str):
        """Change the button icon."""
        img = self.factory.loadIcon(iconName)
        if img:
            self.iconImg = self.factory.toTkImage(img)
            self.iconGray = self.factory.toTkImage(self.factory.toGrayScale(img))

    def setEnabled(self, enabled: bool):
        """Setter for enabled"""
        self.enabled = enabled
        self.lbl.config(image=(self.iconImg if enabled else self.iconGray))
    
    def enableWidget(self, enabled: bool):
        self.setEnabled(enabled)

    def onClick(self, event=None):
        """Click handler."""
        self.log.debug(f'Clicked {self}')
        if self.enabled and self.cmd:
            self.cmd()

    def __str__(self):
        return f'IconButton {self.iconName} enabled:{self.enabled}'


class Label:
    """Wrapper for a ttk label widget."""
    log = logging.getLogger('Label')

    def __init__(self, parent: ttk.Frame, text: str, tooltip=None):
        self.widget = ttk.Label(parent, text='')
        self.setText(text)
        if tooltip:
            self.tt = ToolTip(self.widget, tooltip)
        
    def setText(self, text: str):
        """Set this label's text. May be None."""
        if text is None:
            self.widget.config(text='')
        else:
            self.widget.config(text=text)

    def setColor(self, color: str):
        """Set this label's foreground color."""
        self.widget.config(foreground=color)

    def clear(self):
        """Clears this label's text."""
        self.setText(None)

    def getWdiget(self) -> ttk.Label:
        """Returns the internal ttk label widget."""
        return self.widget
    
    def pack(self, padx=4, pady=4, side=tk.LEFT) -> 'Label':
        """Default widget pack."""
        self.widget.pack(padx=padx, pady=pady, side=side)
        #self.widget.pack(fill=tk.X, padx=4, pady=4)
        return self

    def grid(self, col: int, row: int, padx=4, pady=4) -> 'Label':
        """Default widget grid."""
        self.widget.grid(column=col, row=row, padx=padx, pady=pady)
        return self
    

class BaseWidget():
    """Base superclass for custom input widgets."""
    log = logging.getLogger('BaseWidget')

    def __init__(self, cbkModified, mtdGetter):
        """Constructor with modification callback and value getter method."""
        self.log.debug('Constructor')
        self.cbkModified = cbkModified
        self.mtdGetter = mtdGetter
        self.enabled = False
        self.oWidget = None  # the Tk/Ttk widget
        self.oLabel  = None  # optional Ttk label

    def getObjectValue(self, object):
        """Get the object value using our getter method."""
        value = None
        if object:
            value = self.mtdGetter(object)
        return value

    def getValue(self):
        """Get the current widget value."""
        return None

    def setValue(self, object):
        """Set the widget value from the specified object."""
        pass

    def setLabel(self, oLabel: ttk.Label):
        self.oLabel = oLabel

    def setLabelColor(self, color: str):
        if self.oLabel:
            self.oLabel.configure(foreground=color)
    
    def hasChanges(self, object) -> bool:
        """Check if this widget has changes from the specified object."""
        if object:
            value = self.mtdGetter(object)
            changed = self.getValue() != value
            if changed:
                self.log.debug(f'Changed: input: {self.getValue()} obj: {value}')
            return changed
        return False
    
    def isValid(self) -> bool:
        """Check if this widget has valid inputs."""
        return True
    
    def createWidgets(self, parent: tk.Frame, row: int, col: int):
        pass

    def enableWidget(self, enabled: bool):
        """Enable or disable this widget."""
        self.enabled = enabled
        if self.oWidget:
            self.oWidget['state'] = tk.NORMAL if enabled else tk.DISABLED
    
    def __str__(self) -> str:
        return 'BaseWidget'

    
class IntInput(BaseWidget):
    """An integer input widget based on ttk.Entry."""
    log = logging.getLogger('IntInput')

    def __init__(self, cbkModified, mtdGetter, unit=None):
        """Constructor with modification callback."""
        super().__init__(cbkModified, mtdGetter)
        self.unit = unit

    def setValue(self, object):
        """Set the integer value."""
        self.oWidget.delete(0, tk.END)
        value = self.getObjectValue(object)
        if value is not None:
            self.oWidget.insert(0, f'{value}')

    def getValue(self) -> int:
        """Get the current integer value."""
        value = None
        sValue = self.oWidget.get().strip()
        if sValue:
            value = int(sValue)
        return value
        
    def createWidgets(self, parent: tk.Frame, row: int, col: int):
        """Create widget in parent frame with grid layout."""
        cmdValidate = (parent.register(self.cbkValidate))
        frmWidget = ttk.Frame(parent)
        self.oWidget = ttk.Entry(frmWidget, width=8, validate='all', 
                                validatecommand=(cmdValidate, '%P'))
        frmWidget.grid(row=row, column=col, padx=5, sticky='w')
        self.oWidget.grid(row=0, column=0, padx=0, sticky='w')
        if self.cbkModified:
            self.oWidget.bind('<KeyRelease>', self.cbkModified)
        if self.unit:
            lblUnit = ttk.Label(frmWidget, text=self.unit)
            lblUnit.grid(row=0, column=1, padx=3, sticky='w')

    def cbkValidate(self, input: str) -> bool:
        """Check if input is a digit or empty."""
        return str.isdigit(input) or input == ""
    
    def __str__(self) -> str:
        return 'IntInput'

class FloatInput(IntInput):
    """An float input widget based on ttk.Entry."""
    log = logging.getLogger('FloatInput')

    def __init__(self, cbkModified, mtdGetter, unit=None, precision=2):
        """Constructor with modification callback."""
        super().__init__(cbkModified, mtdGetter, unit)
        self.precision = precision if precision is not None else 2

    def setValue(self, object):
        """Set the integer value."""
        self.oWidget.delete(0, tk.END)
        value = self.getObjectValue(object)
        if value is not None:
            sValue = f"{value:1.{self.precision}f}"
            self.oWidget.insert(0, sValue)

    def getValue(self) -> float:
        """Get the current float value."""
        value = None
        sValue = self.oWidget.get().strip()
        if sValue:
            value = float(sValue)
        return value

    def cbkValidate(self, input: str) -> bool:
        """Check if input is a digit or empty."""
        try:
            val = float(input)
            return True
        except ValueError:
            return False
    
    def __str__(self) -> str:
        return 'FloatInput'
    
class SpinBox(BaseWidget):
    """An Integer selector from a range."""
    log = logging.getLogger('SpinBox')

    def __init__(self, cbkModified, mtdGetter, iMin: int, iMax: int):
        """Constructor with modification callback and range."""
        super().__init__(cbkModified, mtdGetter)
        self.iMin = iMin
        self.iMax = iMax

    def setValue(self, object):
        """Set the integer value."""
        self.oWidget.delete(0, tk.END)
        intValue = 0
        if object is not None:
            intValue = self.mtdGetter(object)
            if intValue is None:
                intValue = 0
        self.oWidget.insert(0, str(intValue))

    def getValue(self) -> int:
        """Get the current int value."""
        return int(self.oWidget.get())
        
    def createWidgets(self, parent: tk.Frame, row: int, col: int):
        """Create widget in parent frame with grid layout."""
        cmdValidate = (parent.register(self.cbkValidate))
        self.oWidget = tk.Spinbox(parent, from_=self.iMin, to=self.iMax, 
                                  command=self.cbkModified, width=8, validate='all', 
                                    validatecommand=(cmdValidate, '%P'))
        self.oWidget.grid(row=row, column=col, padx=4, sticky='w')
        if self.cbkModified:
            self.oWidget.bind('<KeyRelease>', self.cbkModified)

    def cbkValidate(self, input: str) -> bool:
        """Check if input is a digit or empty."""
        return str.isdigit(input) or input == ''
    
    def __str__(self) -> str:
        return f'SpinBox [{self.iMin}:{self.iMax}]'

class TextInput(BaseWidget):
    """A single-line text input widget based on ttk.Entry."""
    log = logging.getLogger('TextInput')

    def __init__(self, cbkModified, mtdGetter, nChars=64):
        """Constructor with modification callback."""
        super().__init__(cbkModified, mtdGetter)
        self.nChars = nChars

    def setValue(self, object):
        """Set the string value."""
        self.oWidget.delete(0, tk.END)
        value = self.getObjectValue(object)
        if value:
            self.oWidget.insert(0, value)

    def getValue(self) -> str:
        """Get the current string value."""
        value = self.oWidget.get().strip()
        if value == '':
            value = None
        return value
    
    def hasChanges(self, object) -> bool:
        """Check if this widget has changes from the specified object."""
        if object:
            objValue = self.mtdGetter(object)
            widValue = self.getValue()
            if (not objValue) and (not widValue):
                return False
        return super().hasChanges(object)
        
    def createWidgets(self, parent: tk.Frame, row: int, col: int):
        """Create widget in parent frame with grid layout."""
        self.oWidget = ttk.Entry(parent, width=self.nChars)
        self.oWidget.grid(row=row, column=col, padx=5, sticky='we')
        if self.cbkModified:
            self.oWidget.bind('<KeyRelease>', self.cbkModified)
    
    def __str__(self) -> str:
        return 'TextInput'
    
class DateTime(TextInput):
    """A text input widget displaying a float value as date and time."""
    log = logging.getLogger('DateTime')

    def __init__(self, cbkModified, mtdGetter):
        """Constructor with modification callback."""
        super().__init__(cbkModified, mtdGetter)
        self.nChars = 20
        self.isFloat = True

    def setValue(self, object):
        """Set the string value."""
        self.oWidget.delete(0, tk.END)
        fvalue = self.getObjectValue(object)
        if fvalue:
            if isinstance(fvalue, float):
                self.oWidget.insert(0, DateTools.timestampToString(fvalue))
                self.isFloat = True
            elif isinstance(fvalue, datetime.datetime):
                self.oWidget.insert(0, DateTools.datetimeToString(fvalue))
                self.isFloat = False
            else:
                self.log.error(f'Unhandled date type {fvalue}')
                self.oWidget.insert(0, 'Error')

    def getValue(self):
        """Get the current timestamp value."""
        sValue = self.oWidget.get().strip()
        if not sValue:
            return None
        if len(sValue) != 19:
            return None
        if self.isFloat:
            return DateTools.stringToTimestamp(sValue)
        else:
            return DateTools.stringToDatetime(sValue)
    
    def hasChanges(self, object) -> bool:
        if object is None:
            return False
        widValue = self.getValue()
        if widValue is None:
            return False
        widValueStr = self.oWidget.get().strip()
        objValueStr = ''
        if self.isFloat:
            objValueStr = DateTools.timestampToString(self.mtdGetter(object))
        else:
            objValueStr = DateTools.datetimeToString(self.mtdGetter(object))
        return widValueStr != objValueStr
        #return super().hasChanges(object)

    def isValid(self) -> bool:
        """Check if the current user input is a valid date."""
        self.log.debug(f'Validation enabled {self.enabled} value {self.oWidget.get().strip()}')
        if not self.enabled:
            return True
        value = self.oWidget.get().strip()
        if value:
            return DateTools.validateDateString(value)
        return False
    
    def __str__(self) -> str:
        return 'DateTime'

class TextArea(BaseWidget):
    """A multi-line text input widget based on tk.Text."""
    log = logging.getLogger('TextArea')

    def __init__(self, name: str, mtdGetter, nLines=6, cbkModified=None):
        """Constructor with modification callback."""
        self.log.info('Constructor for %s', name)
        super().__init__(cbkModified, mtdGetter)
        self.name = name
        self.nLines = nLines

    def setValue(self, object):
        """Set the string value."""
        value = self.getObjectValue(object)
        self.oWidget['state'] = tk.NORMAL
        self.oWidget.delete(1.0, tk.END)
        if value:
            self.oWidget.insert(1.0, value)

    def getValue(self) -> str:
        """Get the current string value."""
        return self.oWidget.get(1.0, tk.END).strip()
    
    def hasChanges(self, object) -> bool:
        """Check if this widget has changes from the specified object."""
        if object:
            objValue = self.mtdGetter(object)
            widValue = self.getValue()
            if (not objValue) and (not widValue):
                return False
        return super().hasChanges(object)
        
    def createWidgets(self, parent: tk.Frame, row: int, col: int, width=32):
        """Create widget in parent frame with grid layout."""
        self.oWidget = tk.Text(parent, width=width, height=self.nLines, wrap=tk.WORD)
        self.oWidget.grid(row=row, column=col, padx=4, sticky='we')
        if self.cbkModified:
            self.oWidget.bind("<<Modified>>", self.cbkModified)

    def enableWidget(self, enabled: bool):
        """Enable or disable this widget."""
        super().enableWidget(enabled)
        self.oWidget.config(bg=('white' if enabled else '#e0e0e0'))

    def resetModified(self):
        """Reset the modified flag."""
        self.oWidget.edit_modified(False)
    
    def __str__(self) -> str:
        return f'TextArea for {self.name}'

class TextReadOnly(BaseWidget):
    """A read-only text widget based on tk.Label."""
    log = logging.getLogger('TextReadOnly')

    def __init__(self, name: str, mtdGetter):
        """Constructor with attribute name."""
        super().__init__(None, mtdGetter)
        self.log.debug('Constructor for %s', name)
        self.name = name

    def setValue(self, object):
        """Set the string value."""
        value = self.getObjectValue(object)
        self.oWidget.configure(text = (value if value is not None else ''))

    def getValue(self) -> str:
        """Get the current string value."""
        return self.oWidget.cget('text')
    
    def hasChanges(self, object) -> bool:
        return False
        
    def createWidgets(self, parent: tk.Frame, row: int, col: int):
        """Create widget in parent frame with grid layout."""
        self.oWidget = ttk.Label(parent)
        self.oWidget.grid(row=row, column=col, padx=5, sticky='w')
    
    def __str__(self) -> str:
        return f'TextReadOnly for {self.name}'

class IntReadOnly(BaseWidget):
    """A read-only integer value."""
    log = logging.getLogger('IntReadOnly')

    def __init__(self, name: str, mtdGetter, unit=None):
        """Constructor with attribute name."""
        super().__init__(None, mtdGetter)
        self.name = name
        self.unit = unit
        self.intValue = None

    def setValue(self, object):
        """Set the string value."""
        value = self.getObjectValue(object) # Must return int
        self.intValue = value
        sValue = str(value) if value is not None else ''
        sUnit  = f' {self.unit}' if self.unit else ''
        self.oWidget.configure(text=f'{sValue}{sUnit}')

    def getValue(self) -> int:
        """Get the current string value."""
        return self.intValue
    
    def hasChanges(self, object) -> bool:
        return False
        
    def createWidgets(self, parent: tk.Frame, row: int, col: int):
        """Create widget in parent frame with grid layout."""
        self.oWidget = ttk.Label(parent)
        self.oWidget.grid(row=row, column=col, padx=5, sticky='w')
    
    def __str__(self) -> str:
        return f'IntReadOnly for {self.name}'
    
class FloatReadOnly(BaseWidget):
    """A read-only float value."""
    log = logging.getLogger('FloatReadOnly')

    def __init__(self, name: str, mtdGetter, unit=None, precision=2):
        """Constructor with attribute name."""
        super().__init__(None, mtdGetter)
        self.name = name
        self.unit = unit
        self.precision = precision
        self.fValue = None

    def setValue(self, object):
        """Set the string value."""
        value = self.getObjectValue(object) # Must return float
        self.fValue = value
        sValue = f"{value:1.{self.precision}f}" if value is not None else ''
        sUnit  = f' {self.unit}' if self.unit else ''
        self.oWidget.configure(text=f'{sValue}{sUnit}')

    def getValue(self) -> float:
        """Get the current float value."""
        return self.fValue
    
    def hasChanges(self, object) -> bool:
        return False
        
    def createWidgets(self, parent: tk.Frame, row: int, col: int):
        """Create widget in parent frame with grid layout."""
        self.oWidget = ttk.Label(parent)
        self.oWidget.grid(row=row, column=col, padx=5, sticky='w')
    
    def __str__(self) -> str:
        return f'FloatReadOnly for {self.name}'
    
class DateTimeReadOnly(TextReadOnly):
    """A read-only label displaying a float value as date and time."""
    log = logging.getLogger('DateTime')

    def __init__(self, name: str, mtdGetter):
        """Constructor with modification callback."""
        super().__init__(name, mtdGetter)

    def setValue(self, object):
        """Set the string value."""
        self.oWidget.configure(text = '')
        fvalue = self.getObjectValue(object)
        if fvalue:
            if isinstance(fvalue, float):
                self.oWidget.configure(text = DateTools.timestampToString(fvalue))
            elif isinstance(fvalue, datetime.datetime):
                self.oWidget.configure(text = DateTools.datetimeToString(fvalue))
            else:
                self.log.error('Unhandled date type %s', fvalue)
                self.oWidget.configure(text = 'Error')
    
    def __str__(self) -> str:
        return f'DateTimeReadOnly for {self.name}'

class ComboBox():
    """A multiple-choice widget based on ttk.Combobox."""
    log = logging.getLogger('ComboBox')

    def __init__(self, cbkModified):
        """Constructor with modification callback."""
        self.log.info('Constructor')
        self.cbkModified = cbkModified

    def setValues(self, values):
        """Set the possible values."""
        self.oCombo['values'] = values

    def setValue(self, value: str):
        """Set the string value."""
        if value is not None:
            self.oCombo.set(value)

    def getValue(self) -> str:
        """Get the current string value."""
        return self.oCombo.get()
    
    def getSelectionIndex(self) -> int:
        """Get the current selection index, 0-based."""
        return self.oCombo.current()
        
    def createWidgets(self, parent: tk.Frame, row: int, col: int):
        """Create widget in parent frame with grid layout."""
        self.oCombo = ttk.Combobox(parent, state='readonly', values=[])
        self.oCombo.grid(row=row, column=col, padx=5, sticky='we')
        if self.cbkModified:
            self.oCombo.bind("<<ComboboxSelected>>", self.cbkModified)

    def enableWidget(self, enabled: bool):
        """Enable or disable this widget."""
        enableWidget(self.oCombo, enabled)
    
    def __str__(self) -> str:
        return 'ComboBox'
    
class ComboBoxRefl(BaseWidget):
    """A multiple-choice widget based on ttk.Combobox."""
    log = logging.getLogger('ComboBoxRefl')

    def __init__(self, cbkModified, mtdGetter):
        """Constructor with modification callback."""
        super().__init__(cbkModified, mtdGetter)

    def setValues(self, values):
        """Set the possible values."""
        self.oCombo['values'] = values

    def setValue(self, object):
        """Set the string value."""
        value = self.getObjectValue(object)
        if value is not None:
            self.oCombo.set(value)

    def getValue(self) -> str:
        """Get the current string value."""
        return self.oCombo.get()
    
    def getSelectionIndex(self) -> int:
        """Get the current selection index, 0-based."""
        return self.oCombo.current()
        
    def createWidgets(self, parent: tk.Frame, row: int, col: int):
        """Create widget in parent frame with grid layout."""
        self.oCombo = ttk.Combobox(parent, state='readonly', values=[])
        self.oCombo.grid(row=row, column=col, padx=5, sticky='we')
        if self.cbkModified:
            self.oCombo.bind("<<ComboboxSelected>>", self.cbkModified)

    def enableWidget(self, enabled: bool):
        """Enable or disable this widget."""
        enableWidget(self.oCombo, enabled)
    
    def __str__(self) -> str:
        return 'ComboBoxRefl'
    
class CheckBox(BaseWidget):
    """A boolean check-box based on ttk.Checkbutton."""
    log = logging.getLogger('CheckBox')

    def __init__(self, cbkModified, mtdGetter, label = ''):
        """Constructor with modification callback."""
        super().__init__(cbkModified, mtdGetter)
        self.label = label
        self.varValue = tk.BooleanVar(value = False)

    def setValue(self, object):
        """Set the boolean value."""
        value = self.getObjectValue(object)
        if value is None:
            self.varValue.set(False)
        else:
            self.varValue.set(value)
        self.enableWidget(value is not None)

    def getValue(self) -> bool:
        """Get the current boolean value."""
        return self.varValue.get()
        
    def createWidgets(self, parent: tk.Frame, row: int, col: int):
        """Create widget in parent frame with grid layout."""
        self.oWidget = ttk.Checkbutton(parent, 
            text = self.label, command = self.cbkModified,
            variable = self.varValue)
        self.oWidget.grid(row=row, column=col, padx=5, sticky='we')

class NavigationLabel(BaseWidget):
    """A read-only clickable label with a navigation action."""
    log = logging.getLogger('NavigationLabel')
    colorLink = '#4200c0'

    def __init__(self, mtdGetter, cbkNavigate):
        super().__init__(None, mtdGetter)
        self.cbkNavigate = cbkNavigate

    def setValue(self, object):
        """Set the string value."""
        value = self.getObjectValue(object)
        self.oWidget.configure(text = (value if value is not None else ''))

    def getValue(self) -> str:
        """Get the current string value."""
        return self.oWidget.cget('text')
    
    def hasChanges(self, object) -> bool:
        return False
    
    def onNavigate(self, evt=None):
        if self.cbkNavigate:
            self.cbkNavigate()
        
    def createWidgets(self, parent: tk.Frame, row: int, col: int):
        """Create widget in parent frame with grid layout."""
        self.oWidget = ttk.Label(parent, foreground=self.colorLink, cursor="hand1")
        self.oWidget.grid(row=row, column=col, padx=5, sticky='w')
        self.oWidget.bind("<Button-1>", self.onNavigate)
    
    def __str__(self) -> str:
        return 'NavigationLabel'

class BaseEditor():
    """Common superclass for edition widgets."""
    log = logging.getLogger('BaseEditor')

    def __init__(self, cbkSave=None, colorLabelDef='black'):
        """Constructor with save callback."""
        self.log.info('Constructor')
        self.object = None
        self.cbkSave = cbkSave
        self.colorLabelDef = colorLabelDef
        self.widgets = []
        self.row = 0
        self.colButton = 0
        self.btnSave = None
        self.btnCancel = None
        self.btnDelete = None

    def geWidgets(self) -> list[BaseWidget]:
        return self.widgets

    def setValue(self, object):
        """Set each widget value from the specified object."""
        self.object = object
        self.enableWidgets()
        for oWidget in self.geWidgets():
            oWidget.setValue(object)
        self.enableWidgets()
        self.hasChanges(object)

    def hasChanges(self, object) -> bool:
        """Check if this editor has changes compared to the specified object."""
        hasChanges = False
        for oWidget in self.geWidgets():
            if not oWidget.isValid():
                oWidget.setLabelColor('red')
            elif oWidget.hasChanges(object):
                oWidget.setLabelColor('orange')
                hasChanges = True
            else:
                oWidget.setLabelColor(self.colorLabelDef)
        return hasChanges

    def onModified(self, evt = None):
        """Callback for widget modifications."""
        #self.log.info('BaseEditor modified cbk')
        self.enableWidgets()

    def onSave(self, evt = None):
        """Save changes to the edited object."""
        pass

    def onCancel(self):
        """Cancel changes to the edited object."""
        self.setValue(self.object)

    def onDelete(self):
        """Delete the edited object."""
        pass

    def createWidgets(self, parent: tk.Frame, title: str):
        """Add the editor widgets to the parent widget."""
        self.frmEdit = ttk.LabelFrame(parent, text=title)
        self.frmEdit.pack(side=tk.TOP, anchor=tk.N, fill=tk.X, expand=False, pady=5)

    def createButtons(self, bSave: bool, bCancel: bool, bDelete: bool):
        """Add save, cancel and delete buttons."""
        self.frmButtons = ttk.Frame(self.frmEdit, padding=5)
        self.frmButtons.grid(row=self.row, column=0, columnspan=2)
        if bSave:
            self.btnSave   = self.addButton('Sauver', self.onSave, 'filesave')
        if bCancel:
            self.btnCancel = self.addButton('Annuler', self.onCancel, 'cancel')
        if bDelete:
            self.btnDelete = self.addButton('Effacer', self.onDelete, 'delete')

    def enableButtons(self, bEnableSave: bool, bEnableCancel: bool, bEnableDelete: bool):
        """Enable save, cancel and delete buttons."""
        if self.btnSave: 
            self.btnSave.enableWidget(bEnableSave)
        if self.btnCancel: 
            self.btnCancel.enableWidget(bEnableCancel)
        if self.btnDelete: 
            self.btnDelete.enableWidget(bEnableDelete)

    def addButton(self, label: str, cmd, icon=None) -> Button:
        """Add a button with label, command, and optional icon."""
        btn = Button(self.frmButtons, label, cmd, icon)
        btn.grid(0, self.colButton)
        self.colButton += 1
        return btn

    def addText(self, label: str, mtdGetter, nChars=64) -> TextInput:
        """Add a single-line text input."""
        oLabel = self.addLabel(label)
        oInput = TextInput(self.onModified, mtdGetter, nChars)
        oInput.createWidgets(self.frmEdit, self.row, 1)
        self.addWidget(oInput, oLabel)
        return oInput
    
    def addTextArea(self, label: str, mtdGetter, nLines=6, width=64) -> TextArea:
        """Add a multi-line text input."""
        oLabel = self.addLabel(label)
        oInput = TextArea(label, mtdGetter, nLines, self.onModified)
        oInput.createWidgets(self.frmEdit, self.row, 1, width)
        self.addWidget(oInput, oLabel)
        return oInput
    
    def addTextReadOnly(self, label: str, mtdGetter) -> TextReadOnly:
        """Add a read-only text."""
        oLabel = self.addLabel(label)
        oInput = TextReadOnly(label, mtdGetter)
        oInput.createWidgets(self.frmEdit, self.row, 1)
        self.addWidget(oInput, oLabel)
        return oInput
    
    def addIntInput(self, label: str, mtdGetter, unit=None) -> IntInput:
        """Add an integer input."""
        oLabel = self.addLabel(label)
        oInput = IntInput(self.onModified, mtdGetter, unit)
        oInput.createWidgets(self.frmEdit, self.row, 1)
        self.addWidget(oInput, oLabel)
        return oInput
    
    def addComboBox(self, label: str, values) -> ComboBox:
        """Add a combo box."""
        oLabel = self.addLabel(label)
        oCombo = ComboBox(self.onModified)
        oCombo.createWidgets(self.frmEdit, self.row, 1)
        oCombo.setValues(values)
        self.row += 1
        return oCombo
    
    def addComboBoxRefl(self, label: str, mtdGetter, values) -> ComboBoxRefl:
        """Add a combo box."""
        oLabel = self.addLabel(label)
        oCombo = ComboBoxRefl(self.onModified, mtdGetter)
        oCombo.createWidgets(self.frmEdit, self.row, 1)
        oCombo.setValues(values)
        self.addWidget(oCombo, oLabel)
        return oCombo
    
    def addCheckBox(self, label: str, mtdGetter, text = '') -> CheckBox:
        """Add a check box."""
        oLabel = self.addLabel(label)
        oCheckBox = CheckBox(self.onModified, mtdGetter, text)
        oCheckBox.createWidgets(self.frmEdit, self.row, 1)
        self.addWidget(oCheckBox, oLabel)
        return oCheckBox

    def addSpinBox(self, label: str, mtdGetter, iMin: int, iMax: int) -> SpinBox:
        """Add a integer range input."""
        oLabel = self.addLabel(label)
        oInput = SpinBox(self.onModified, mtdGetter, iMin, iMax)
        oInput.createWidgets(self.frmEdit, self.row, 1)
        self.addWidget(oInput, oLabel)
        return oInput

    def addDateTime(self, label: str, mtdGetter) -> DateTime:
        """Add a single-line date-time input."""
        oLabel = self.addLabel(label)
        oInput = DateTime(self.onModified, mtdGetter)
        oInput.createWidgets(self.frmEdit, self.row, 1)
        self.addWidget(oInput, oLabel)
        return oInput
    
    def addDateTimeReadOnly(self, label: str, mtdGetter) -> TextReadOnly:
        """Add a read-only text."""
        oLabel = self.addLabel(label)
        oInput = DateTimeReadOnly(label, mtdGetter)
        oInput.createWidgets(self.frmEdit, self.row, 1)
        self.addWidget(oInput, oLabel)
        return oInput
    
    def addNavigationLabel(self, label: str, mtdGetter, cbkNavigate) -> NavigationLabel:
        """Add a navigation label."""
        oLabel = self.addLabel(label)
        oWidget = NavigationLabel(mtdGetter, cbkNavigate)
        oWidget.createWidgets(self.frmEdit, self.row, 1)
        self.addWidget(oWidget, oLabel)
        return oWidget

    def addCustomWidget(self, label: str, oWidget: BaseWidget):
        """Add a custome edition widget."""
        oLabel = self.addLabel(label, 'w')
        oWidget.createWidgets(self.frmEdit, self.row, 1)
        self.addWidget(oWidget, oLabel)
        return oWidget

    def addLabel(self, label: str, sticky='nw') -> ttk.Label:
        """Add an attribute label at the specified row."""
        oLabel = ttk.Label(self.frmEdit, text=label)
        oLabel.grid(row=self.row, column=0, sticky=sticky, padx=4)
        return oLabel

    def addWidget(self, oWidget: BaseWidget, oLabel: ttk.Label):
        """Add a widget and bump the row count."""
        self.widgets.append(oWidget)
        oWidget.setLabel(oLabel)
        self.row += 1

    def enableWidgets(self, enabled=False):
        """Enable our internal widgets."""
        for oWidget in self.geWidgets():
            oWidget.enableWidget(enabled)

    def __str__(self) -> str:
        return 'BaseEditor'


class SearchBar():
    """An iterative search bar widget."""
    log = logging.getLogger("SearchBar")

    def __init__(self, parent: tk.Frame, width: int, cbkSearch):
        """Constructor."""
        self.cbkSearch = cbkSearch
        self.txtInput = ttk.Entry(parent)
        if width:
            self.txtInput.config(width=width)
        self.txtInput.pack(side=tk.LEFT, padx=(4, 0), fill=tk.X, expand=True)
        self.txtInput.bind('<Return>', self.onSearch)
        self.btnClear  = IconButton(parent, 'clear-bar', 'Effacer', self.onClear, 6)
        self.btnSearch = IconButton(parent, 'find', 'Chercher', self.onSearch, 6)

    def onClear(self, event=None):
        self.txtInput.delete(0, tk.END)
        self.txtInput.focus_set()

    def onSearch(self, event=None):
        """Search button callback."""
        input = self.txtInput.get()
        if input and len(input) > 2:
            self.cbkSearch(input)

    def enableWidget(self, enabled: bool):
        """Enable widget."""
        enableWidget(self.txtInput, enabled)
        self.btnSearch.setEnabled(enabled)
        self.btnClear.setEnabled(enabled)

    def __str__(self) -> str:
        return 'SearchBar'
    

class MonthYearSelector:
    """Selector for month and year."""
    log = logging.getLogger('MonthYearSelector')

    def __init__(self, cbkModified):
        """Constructor."""
        self.cbkModified = cbkModified
        dtNow = DateTools.nowDatetime()
        self.month = dtNow.month
        self.year  = dtNow.year

    def setValue(self, month: int, year: int):
        self.month = month
        self.year  = year
        self.cboMonth.setValue(DateTools.aMonthFr[self.month-1])
        self.spiYear.setValue(self)

    def setValueDatetime(self, at: datetime.datetime):
        self.setValue(at.month, at.year)
    
    def getMonth(self):
        return self.month
    
    def getYear(self, obj=None):
        return self.year

    def getValueDatetime(self) -> datetime.datetime:
        """Returns the start of the selected month and year."""
        return datetime.datetime(self.year, self.month, 1)
    
    def onModified(self, event=None):
        self.year  = self.spiYear.getValue()
        self.month = self.cboMonth.getSelectionIndex()+1
        self.cbkModified()

    def addMonth(self, amount: int):
        self.month += amount
        if self.month > 12:
            self.month = 1
            self.year += 1
        if self.month < 1:
            self.month = 12
            self.year -= 1
        self.cboMonth.setValue(DateTools.aMonthFr[self.month-1])
        self.spiYear.setValue(self)
        self.cbkModified()

    def onPrev(self):
        self.addMonth(-1)

    def onNext(self):
        self.addMonth(1)

    def onToday(self):
        dtNow = DateTools.nowDatetime()
        self.setValue(dtNow.month, dtNow.year)
        self.frmMain.focus()
        self.cbkModified()

    def createWidgets(self, parent: ttk.Frame, side=tk.TOP, pady=5):
        """Create our widgets in the parent frame."""
        self.frmMain = ttk.Frame(parent)
        self.frmMain.pack(side=side, anchor=tk.N, fill=tk.X, expand=False, pady=pady)

        self.btnPrev = IconButton(self.frmMain, 'prev', 'Précédant', self.onPrev, 0, False)
        self.btnPrev.lbl.grid(row=0, column=0)

        self.cboMonth = ComboBox(self.onModified)
        self.cboMonth.createWidgets(self.frmMain, 0, 1)
        self.cboMonth.setValues(DateTools.aMonthFr)
        self.cboMonth.setValue(DateTools.aMonthFr[self.month-1])

        self.spiYear = SpinBox(self.onModified, self.getYear, 2010, self.year)
        self.spiYear.createWidgets(self.frmMain, 0, 2)
        self.spiYear.setValue(self)

        self.btnToday = IconButton(self.frmMain, 'today', "Aujourd'hui", self.onToday, 0, False)
        self.btnToday.lbl.grid(row=0, column=3)

        self.btnNext = IconButton(self.frmMain, 'next', 'Suivant', self.onNext, 0, False)
        self.btnNext.lbl.grid(row=0, column=4)


class ToolTip():
    """Create a tooltip for a given widget."""

    def __init__(self, widget: tk.Widget, text='widget info'):
        self.waittime = 500     #milliseconds
        self.wraplength = 180   #pixels
        self.widget = widget
        self.text = text
        self.widget.bind("<Enter>", self.enter)
        self.widget.bind("<Leave>", self.leave)
        self.widget.bind("<ButtonPress>", self.leave)
        self.id = None
        self.tw = None

    def enter(self, event=None):
        self.schedule()

    def leave(self, event=None):
        self.unschedule()
        self.hidetip()

    def schedule(self):
        self.unschedule()
        self.id = self.widget.after(self.waittime, self.showtip)

    def unschedule(self):
        id = self.id
        self.id = None
        if id:
            self.widget.after_cancel(id)

    def showtip(self, event=None):
        x = y = 0
        x, y, cx, cy = self.widget.bbox("insert")
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 20
        # creates a toplevel window
        self.tw = tk.Toplevel(self.widget)
        # Leaves only the label and removes the app window
        self.tw.wm_overrideredirect(True)
        self.tw.wm_geometry("+%d+%d" % (x, y))
        label = tk.Label(self.tw, text=self.text, justify='left',
                       background="#ffffd0", relief='solid', borderwidth=1,
                       wraplength = self.wraplength, foreground='#303030')
        label.pack(ipadx=1)

    def hidetip(self):
        tw = self.tw
        self.tw= None
        if tw:
            tw.destroy()

class ContextMenuAction:
    """Container class for contextual menu actions."""
    log = logging.getLogger('ContextMenuAction')

    def __init__(self, label: str, cbkExecute, cbkEnable=None):
        self.label = label
        self.cbkExecute = cbkExecute
        self.cbkEnable = cbkEnable

class ContextMenu:
    log = logging.getLogger('ContextMenu')

    def __init__(self, root: tk.Tk, name: str):
        self.log.info('Constructor')
        self.widget = tk.Menu(root, tearoff=0)
        self.name = name
        self.actions = []

    def addAction(self, label: str, cbkExecute, cbkEnable=None):
        action = ContextMenuAction(label, cbkExecute, cbkEnable)
        self.actions.append(action)
        self.widget.add_command(label=label, command=cbkExecute)

    def enableAction(self, action: ContextMenuAction, enabled: bool):
        state = 'normal' if enabled else 'disabled'
        self.widget.entryconfig(action.label, state=state)

    def addSeparator(self):
        self.widget.add_separator()

    def show(self, x: int, y: int, obj):
        """Displays the context menu at the root x,y coords."""
        for action in self.actions:
            enabled = action.cbkEnable(obj) if action.cbkEnable else False
            self.enableAction(action, enabled)
        try:
            #self.widget.post(x, y)
            self.widget.tk_popup(x, y)
        finally:
            self.widget.grab_release()

    def hide(self):
        """Hides the context menu."""
        self.widget.unpost()

    def __str__(self):
        return f'ContextMenu for {self.name}'

class ProgressBar:
    """A progress bar widget."""
    log = logging.getLogger('ProgressBar')

    def __init__(self, name: str, total: int):
        self.name = name
        self.palette = GreenRedPalette()
        self.timer = Timer()
        self.height = 20
        self.total = total
        self.at = 0

    def setTotal(self, total: int):
        self.total = total

    def increment(self):
        self.at += 1
        frac = self.at/self.total
        color = self.palette.getColorHex(1.0 - frac)
        width = self.canvas.winfo_width()
        self.log.debug(f'Increment to {self.at}/{self.total} width {width}px')
        self.canvas.delete("all")
        self.canvas.create_rectangle(0, 0, frac*width, self.height, fill=color, outline=color)
        self.canvas.winfo_toplevel().update()

    def reset(self, total=None):
        self.at = 0
        if total:
            self.total = total
        self.canvas.delete("all")
        self.canvas.winfo_toplevel().update()
        self.timer.start()

    def getEstimatedTimeLeft(self) -> str:
        if self.total == 0 or self.at == 0:
            return None
        elapsed = self.timer.getElapsedSeconds()
        remaining = elapsed*(self.total-self.at)/self.at
        self.log.info(f'Task took {elapsed:.4f}s for {self.at}/{self.total}, remaining: {remaining:.4f}s')
        return TextTools.durationToString(remaining)

    def createWidgets(self, parent: ttk.Frame, side=tk.TOP, pady=5):
        self.canvas = tk.Canvas(parent, height=self.height, bg='#606060')

    def show(self):
        self.canvas.pack(side=tk.LEFT, pady=5, fill=tk.X)

    def hide(self):
        self.canvas.pack_forget()

    def __str__(self):
        return f'ProgressBar for {self.name}'
