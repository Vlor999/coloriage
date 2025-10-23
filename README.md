# coloriage

## How to display the images with triangles

You must be at the root of the repo. So, you must have something like that withe the command `tree`:

```bash
.
├── data
│   ├── SketchesColoriage
│   │   ├── Dino.png
│   │   ├── Kitty.png
│   │   ├── Lady.png
│   │   ├── Santa.png
│   │   ├── Sparta.png
│   │   └── Witch.png
│   └── SketchesColoriage.zip
├── docs
│   └── InteractiveSimplificationforHAL.pdf
├── main.py
├── Makefile
├── pyproject.toml
├── README.md
├── src
│   ├── __pycache__
│   │   └── params.cpython-311.pyc
│   ├── IOHandler
│   │   ├── __pycache__
│   │   │   ├── display.cpython-311.pyc
│   │   │   └── reader.cpython-311.pyc
│   │   ├── display.py
│   │   └── reader.py
│   ├── params.py
│   ├── Timer
│   │   ├── __pycache__
│   │   │   └── Timer.cpython-311.pyc
│   │   └── Timer.py
│   └── triangulation
│       ├── __pycache__
│       │   └── triangulation.cpython-311.pyc
│       └── triangulation.py
├── tests
└── uv.lock
```
or something similiar.
Then you can run the command to display the files with triangles:

```bash
uv run python -m src.IOHandler.display
```