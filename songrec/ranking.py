"""Rank songs from a listener's known tracks and evaluate by hiding one track."""

import random

import numpy as np
import pandas as pd


# Weights are in the order genre, era, language. Fix these before evaluation.
WEIGHTS = {
    "genre": (1, 0, 0),
    "equal": (1, 1, 1),
    "double_genre": (2, 1, 1),
    "no_genre": (0, 1, 1),  # Paired interpretation experiment for "equal".
}
EVALUATION_METHODS = ("random", "genre", "equal", "double_genre")
COMPONENTS = ("genre_match", "era_match", "language_overlap")


class SongRecommender:
    """Score each candidate by its mean similarity to the visible profile songs."""

    def __init__(self, catalog, seed=3262):
        self.catalog = catalog.set_index("track_id", verify_integrity=True).sort_index()
        self.seed = seed

        # A song has one genre, one era and any number of language indicators.
        genre = pd.get_dummies(self.catalog["genre"], prefix="genre", dtype=int)
        era = pd.get_dummies(self.catalog["era"], prefix="era", dtype=int)
        tags = self.catalog["languages"]
        language_names = sorted({tag for song_tags in tags for tag in song_tags})
        language = pd.DataFrame(
            {f"language_{tag}": [int(tag in song_tags) for song_tags in tags]
             for tag in language_names},
            index=self.catalog.index,
        )
        self.features = pd.concat([genre, era, language], axis=1)

        # For binary rows, the dot product counts shared active indicators.
        # For a one-hot field it therefore equals 1 on an exact match, else 0.
        genre_vectors = genre.to_numpy(dtype=int)
        era_vectors = era.to_numpy(dtype=int)
        language_vectors = language.to_numpy(dtype=int)
        shared = language_vectors @ language_vectors.T
        tag_count = language_vectors.sum(axis=1)
        union = tag_count[:, None] + tag_count[None, :] - shared
        language_jaccard = np.divide(
            shared, union, out=np.zeros_like(shared, dtype=float), where=union > 0
        )
        self._pair_scores = {
            "genre_match": genre_vectors @ genre_vectors.T,
            "era_match": era_vectors @ era_vectors.T,
            "language_overlap": language_jaccard,
        }

        # One shuffled catalog order breaks ties reproducibly across all setups.
        # Sorting by track ID first makes this independent of input row order.
        order = list(self.catalog.index)
        random.Random(seed).shuffle(order)
        self._tie_order = pd.Series(range(len(order)), index=order)

    def recommend(self, visible_ids, method="equal", k=10):
        """Return k unseen tracks with their ranks, component similarities and score.

        Each component is the mean of the candidate's pairwise similarities to
        the distinct visible songs. For the random baseline the score is a
        random sorting key; its displayed components do not affect the ranking.
        """
        visible = sorted(set(visible_ids))
        if not visible:
            raise ValueError("Provide at least one visible track.")
        known_positions = self.catalog.index.get_indexer(visible)
        if (known_positions < 0).any():
            raise ValueError("The profile contains a track outside the song catalog.")
        if k < 1 or k > len(self.catalog) - len(visible):
            raise ValueError("k must be positive and fit the number of eligible tracks.")
        if method not in WEIGHTS and method != "random":
            raise ValueError(f"Unknown scoring method: {method}")

        candidates = self.catalog.copy()
        for component, pairs in self._pair_scores.items():
            candidates[component] = pairs[:, known_positions].mean(axis=1)
        candidates = candidates.drop(index=visible)

        if method == "random":
            # A separate reproducible draw for each distinct visible profile.
            # Neither the hidden song's identity nor its genre enters this seed.
            rng = random.Random(f"{self.seed}:random:{visible!r}")
            candidates["score"] = [rng.random() for _ in range(len(candidates))]
        else:
            weights = WEIGHTS[method]
            scores = candidates.loc[:, list(COMPONENTS)].to_numpy() @ weights
            # Equivalent rational scores can differ by floating-point noise.
            candidates["score"] = np.round(scores / sum(weights), 12)

        candidates["tie_order"] = self._tie_order
        ranked = candidates.sort_values(["score", "tie_order"], ascending=[False, True])
        top = ranked.head(k).drop(columns="tie_order").reset_index()
        top.insert(0, "rank", range(1, len(top) + 1))
        return top


def evaluate(model, preferences, k=10):
    """Hide each distinct song in each eligible profile and compare all methods.

    Precision at k is the fraction of the returned tracks with the hidden
    song's catalog genre. The hidden song remains an eligible candidate.
    Every trial has equal weight when computing the mean for each method.
    """
    score_name = f"precision_at_{k}"
    mean_name = f"mean_{score_name}"
    records = []
    for student_id, group in preferences.groupby("student_id", sort=True):
        profile = sorted(set(group["track_id"]))
        if len(profile) < 2:
            continue
        for hidden in profile:
            visible = [track for track in profile if track != hidden]
            hidden_genre = model.catalog.at[hidden, "genre"]
            for method in EVALUATION_METHODS:
                top = model.recommend(visible, method=method, k=k)
                hits = int(top["genre"].eq(hidden_genre).sum())
                records.append({
                    "student_id": student_id,
                    "hidden_track_id": hidden,
                    "hidden_genre": hidden_genre,
                    "method": method,
                    "genre_hits": hits,
                    score_name: hits / k,
                    "recommended_ids": tuple(top["track_id"]),
                })
    if not records:
        raise ValueError("Evaluation requires a student with two or more distinct songs.")

    cases = pd.DataFrame.from_records(records)
    grouped = cases.groupby("method", sort=False)
    summary = grouped.agg(
        cases=("genre_hits", "size"),
        total_genre_hits=("genre_hits", "sum"),
        **{mean_name: (score_name, "mean")},
    )
    summary["delta_vs_random"] = summary[mean_name] - summary.at["random", mean_name]
    return cases, summary.reset_index()
