
from abc import ABC, abstractmethod


class BaseTransaction(ABC):

    @abstractmethod
    def execute(self):
        pass

    @abstractmethod
    def get_details(self):
        pass
