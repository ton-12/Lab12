from dataclasses import dataclass


@dataclass(frozen=True)
class Magazzino:
    id: int
    nome: str
    citta: str
    superficie: float
    capienza: int
    attivo: bool

    def __str__(self):
        return f"[{self.id}] {self.nome} ({self.citta})"
