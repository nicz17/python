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
from weight import BMIValue, WeightValue
from SettingsLoader import SettingsLoader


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
        self.home = f'{Path.home()}/Documents/Asclepyos'
        loader = SettingsLoader(f'{self.home}/settings.json')
        loader.loadSettings()
        self.settings = loader.getSettingsDict()
        self.csvfile = f'{self.home}/poids.csv'
        self.dfWeight = None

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

    def getCurrentBMI(self) -> BMIValue:
        # IMC=M/T2, avec M la masse corporelle (en kilogrammes) et T la stature (en mètres)
        height = self.settings['body']['height']
        weight = self.getLatestWeight()
        if height and weight:
            return BMIValue(weight, height)
        # 16,5 à 18,5- maigreur, 18,5 à 25- poids normal, 25 à 30- surpoids
        # Calcul poids normal max
        return None

    def __str__(self):
        return 'AsclepyosManager'


def testManager():
    """Unit test for manager"""
    mgr = AsclepyosManager()
    mgr.log.info('Testing AsclepyosManager')
    mgr.loadWeightData()
    mgr.log.info(mgr.getCurrentBMI())
    bmiEsti = BMIValue(64.5, 1.68)
    mgr.log.info(bmiEsti)

if __name__ == '__main__':
    logging.basicConfig(format="%(levelname)s %(name)s: %(message)s",
        level=logging.INFO, handlers=[logging.StreamHandler()])
    testManager()




