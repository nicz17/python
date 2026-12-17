"""
Module for the Asclepyos manager.
"""

__author__ = "Nicolas Zwahlen"
__copyright__ = "Copyright 2026 N. Zwahlen"
__version__ = "1.0.0"

import datetime as dt
import logging
import os
import pandas as pd

from pathlib import Path
from weight import WeightValue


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
        self.dfWeight = None
        self.csvfile = f'{Path.home()}/Documents/poids.csv'

    def loadWeightData(self) -> pd.DataFrame:
        """Read weight data from CSV file."""
        self.log.info(f'Loading weight data from {self.csvfile}')
        if not os.path.exists(self.csvfile):
            self.log.error(f'No such file: {self.csvfile}')
            raise AsclepyosException(f"Le fichier {self.csvfile} n'existe pas")
        
        df = pd.read_csv(self.csvfile, sep=';')
        df['date'] = pd.to_datetime(df['date'])
        self.dfWeight = df
        self.log.info(f'Loaded dataframe with {df.shape[0]} rows')
        self.log.debug(df)
        self.log.info(f'Mean weight: {df["poids"].mean():.1f}kg')
        self.log.info(f'Latest weight: {df["poids"].iloc[-1]:.1f}kg')

    def getWeightData(self) -> pd.DataFrame:
        """Get the weight dataframe."""
        if self.dfWeight is None:
            self.loadWeightData()
        return self.dfWeight

    def saveWeightValue(self, value: WeightValue):
        """Save a new weight value to dataframe and CSV file."""
        self.log.info(f'Saving {value}')
        if self.dfWeight is None:
            self.dfWeight = pd.DataFrame(columns=['date', 'poids', 'inc', 'comment'])
        if self.dfWeight is not None:
            row = [value.at, value.value, 0.1, value.comment]
            self.dfWeight.loc[len(self.dfWeight)] = row
            self.log.debug(self.dfWeight)
            self.dfWeight.to_csv(self.csvfile, sep=';', index=False, 
                                 date_format='%Y.%m.%d %H:%M')

    def getLatestWeight(self) -> float:
        """Return latest weight value in dataframe."""
        if self.dfWeight is None:
            self.loadWeightData()
        if self.dfWeight is not None:
            return self.dfWeight["poids"].iloc[-1]
        
    def getLatestWeightAt(self) -> dt.datetime:
        """Return latest weight timestamp in dataframe."""
        if self.dfWeight is None:
            self.loadWeightData()
        if self.dfWeight is not None:
            return self.dfWeight['date'].iloc[-1]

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




