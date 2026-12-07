# OEA - Práctica 1: Dilema del prisionero iterado

Práctica 1 de Optimización Exacta y Aproximada (Máster, UPM).

- `OEA_Practica1.ipynb`: enunciado y solución, ejecutado con salidas.
- `src/`: las clases del notebook (dilema, jugadores, partida, torneo y evolución) como paquete de Python. El `Tournament` de `src/` admite además clases de jugador y otro dilema, y copia los jugadores repetidos; con los mismos datos da los mismos resultados que el notebook.
- `main.py`: torneo de ejemplo con las condiciones del campeonato (`uv run python main.py`).

## Entorno

Entorno gestionado con [uv](https://docs.astral.sh/uv/):

```bash
uv sync
uv run --with nbconvert jupyter nbconvert --to notebook --execute --inplace OEA_Practica1.ipynb
```

O abrir el notebook en VS Code / Jupyter con el kernel de `.venv`.
