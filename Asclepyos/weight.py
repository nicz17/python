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