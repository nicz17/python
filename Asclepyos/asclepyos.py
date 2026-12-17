#!/usr/bin/env python3

"""
 Asclepyos app main entry point.
"""

__author__ = "Nicolas Zwahlen"
__copyright__ = "Copyright 2026 N. Zwahlen"
__version__ = "1.0.0"

import logging

from moduleInput import ModuleInput
from TabsApp import TabsApp


class AsclepyosApp(TabsApp):
    """Asclepyos App window."""
    log = logging.getLogger('AsclepyosApp')

    def __init__(self) -> None:
        """Constructor. Create window and modules."""
        self.iHeight = 1000
        self.iWidth  = 1600
        sGeometry = f'{self.iWidth}x{self.iHeight}'
        super().__init__('Asclepyos App', sGeometry, 'health')
        self.log.info('Welcome to Asclepyos v' + __version__)

        ModuleInput(self)


def configureLogging():
    """
    Configures logging to have timestamped logs at INFO level
    on stdout and in a log file.
    """

    logging.basicConfig(
        format = '%(asctime)s %(levelname)s %(name)s: %(message)s',
        datefmt = '%Y.%m.%d %H:%M:%S',
        level = logging.INFO,
        handlers = [
            #logging.FileHandler("asclepyos.log"),
            logging.StreamHandler()
        ])

def main():
    """Asclepyos main entry point."""
    app = AsclepyosApp()
    app.run()

configureLogging()
main()