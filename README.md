# Finding the next ten songs

Given a student's submitted songs, this project ranks ten other tracks in the class catalog by genre, release era, and song language. The notebook reproduces the class survey audit, four figures, comparison of four methods, three example recommendation lists, and the feature-removal experiment.

## Run the analysis

1. Use Python 3.12. Unzip the course-provided song dataset and place its CSV at `data/Song_Recommendations_masked.csv` under this directory. Create the `data` directory if needed.
2. From this directory, run `python -m venv .venv` and activate the environment. On macOS/Linux, use `source .venv/bin/activate`. On Windows PowerShell, use `.venv\Scripts\Activate.ps1`.
3. Run `python -m pip install -r requirements.txt`, then `python -m notebook Song_Recommendation.ipynb`.
4. Select the environment's Python kernel and run all cells in order. The executed copy also contains the original figures and tables for inspection.

## How the code is organized

| File | What it does |
|---|---|
| `Song_Recommendation.ipynb` | Walks through the data, models, evaluation, and interpretation. |
| `songrec/data.py` | Turns the raw survey into a song catalog and distinct student–song preferences. |
| `songrec/figures.py` | Draws each figure from the cleaned catalog. |
| `songrec/ranking.py` | Encodes song features, ranks unseen tracks, and evaluates each eligible hideout. |

For the supplied data and the documented alias rules, the expected catalog has 256 tracks. The evaluation has 105 hidden songs from 33 students and 420 lists across four methods. The equal-weight method records 429 matching-genre tracks in 1,050 recommendation slots. Repeated runs use the same seed (3262).
