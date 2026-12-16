"""
Module for the Asclepyos manager.
"""

__author__ = "Nicolas Zwahlen"
__copyright__ = "Copyright 2026 N. Zwahlen"
__version__ = "1.0.0"

import logging
import os
import pandas as pd

from pathlib import Path


class AsclepyosException(Exception):
    """Subclass of Exception for Asclepyos error handling."""
    pass

class AsclepyosManager:
    """Singleton manager for Asclepyos app."""
    log = logging.getLogger('AsclepyosManager')
    _instance = None

    def __new__(cls):
        """Create a singleton object."""
        if cls._instance is None:
            cls._instance = super(AsclepyosManager, cls).__new__(cls)
            cls._instance.log.info('Created the AsclepyosManager singleton')
            cls._instance.init()
        return cls._instance

    def __init__(self):
        """Constructor. Unused as this is a singleton."""
        pass

    def init(self):
        """Initialize members."""
        pass

    def loadWeightData(self) -> pd.DataFrame:
        """Read weight data from CSV file."""
        filename = f'{Path.home()}/Documents/poids.csv'
        self.log.info(f'Loading weight data from {filename}')
        if not os.path.exists(filename):
            self.log.error(f'No such file: {filename}')
            raise AsclepyosException(f"Le fichier {filename} n'existe pas")
        
        df = pd.read_csv(filename, sep=';')
        df['date'] = pd.to_datetime(df['date'])
        self.log.debug(df)
        self.log.info(f'Mean weight: {df["poids"].mean():.1f}kg')
        return df

    def __str__(self):
        return 'AsclepyosManager'


def testManager():
    """Unit test for manager"""
    mgr = AsclepyosManager()
    mgr.log.info('Testing AsclepyosManager')
    mgr.loadWeightData()

if __name__ == '__main__':
    logging.basicConfig(format="%(levelname)s %(name)s: %(message)s",
        level=logging.INFO, handlers=[logging.StreamHandler()])
    testManager()




