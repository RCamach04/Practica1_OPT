# OEA - Práctica 1: Dilema del prisionero iterado

Práctica 1 de Optimización Exacta y Aproximada (Máster, UPM).

- `OEA_Practica1.ipynb`: enunciado y solución, ejecutado con salidas.
- `src/`: las clases del notebook (dilema, jugadores, partida, torneo y evolución) como paquete de Python.
- `main.py`: torneo de ejemplo con las condiciones del campeonato (`uv run python main.py`).

## Entorno

Entorno gestionado con [uv](https://docs.astral.sh/uv/):

```bash
uv sync
uv run --with nbconvert jupyter nbconvert --to notebook --execute --inplace OEA_Practica1.ipynb
```

O abrir el notebook en VS Code / Jupyter con el kernel de `.venv`.
