"""
Weight measurement data.
"""

import datetime as dt

class WeightValue:
    """A weight value in kg."""

    def __init__(self, at: dt.datetime, value: float, comment: str):
        self.at = at
        self.value = value
        self.comment = comment

    def getAt(self) -> dt.datetime:
        return self.at

    def setAt(self, at: dt.datetime):
        self.at = at

    def getValue(self) -> float:
        return self.value

    def setValue(self, value: float):
        self.value = value

    def getComment(self) -> str:
        return self.comment

    def setComment(self, comment: str):
        self.comment = comment

    def __str__(self):
        return f'WeightValue {self.at} {self.value}kg'

class BMIValue:
    """Body mass index value and related."""

    def __init__(self, weight: float, height: float):
        self.height = height
        self.weight = weight
        self.bmi = weight/(height*height)
        self.weightIdeal = 21.75*height*height
        self.weightMax   = 25.00*height*height

    def getBMI(self) -> float:
        return self.bmi

    def getWeightIdeal(self) -> float:
        return self.weightIdeal

    def getWeightMax(self) -> float:
        return self.weightMax

    def getNorm(self) -> str:
        if self.bmi > 30.0:
            return 'Obésité'
        if self.bmi > 25.0:
            return f'Surpoids (+{(self.weight - self.weightMax):.1f} kg)'
        if self.bmi > 18.5:
            return 'Normal'
        if self.bmi > 16.5:
            return 'Maigreur'
        return 'Dénutrition'

    def __str__(self):
        return f'BMI {self.bmi:.1f}kg/m2, ideal {self.weightIdeal:.1f}kg, max {self.weightMax:.1f}kg'
