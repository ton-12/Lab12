from dataclasses import dataclass
from datetime import timedelta


@dataclass(frozen=True)
class Rotta:
    id: int
    id_magazzino1: int
    id_magazzino2: int
    distanza: float
    tipo_strada: str
    durata: timedelta
    anno: int
