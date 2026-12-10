"""Build a catalog of songs while retaining each student's distinct submissions."""

import json
from collections import Counter
from pathlib import Path

import pandas as pd


SURVEY_COLUMNS = {
    "Timestamp": "timestamp",
    "Your Unique ID\nNote, you will need to use this ID for the rest of the semester "
    "to keep it  consistent (all lower case)": "student_id",
    "Your Gender": "gender",
    "Your hometown": "hometown",
    "What language do you primarily use in daily life? select all that applied": "daily_language",
    "Song name": "title",
    "Artist": "artist",
    "Genre": "genre",
    "Language of the song (select all that applied)": "song_language",
    "Song release year": "era",
}

# Scope the two reviewed artist corrections to these particular recordings.
ARTIST_ALIASES = {
    ("agora hills", "doha cat"): "Doja Cat",
    ("agora hills", "doja cat"): "Doja Cat",
    ("paris", "chainsmokers"): "The Chainsmokers",
    ("paris", "the chainsmokers"): "The Chainsmokers",
}
GENRE_ALIASES = {
    "folk/pop": "Folk Pop",
    "folk pop": "Folk Pop",
    "videogame music": "Video Game",
    "video game": "Video Game",
}
NO_LYRICS = {"instrumental", "no language", "no lyrics", "none"}


def _text(value) -> str:
    """Trim each field and collapse repeated whitespace without changing case."""
    return "" if pd.isna(value) else " ".join(value.split())


def _language_tags(value) -> tuple[str, ...]:
    """An explicitly lyric-free song has a tag; an absent answer has no tags."""
    tags = set()
    for item in _text(value).split(";"):
        tag = item.strip()
        if tag:
            tags.add("No lyrics" if tag.casefold() in NO_LYRICS else tag.capitalize())
    return tuple(sorted(tags))


def _consensus(reports, column, fallback):
    """One vote per student. The earliest nonempty report breaks ties."""
    votes = {}
    for student_id, value in zip(reports["student_id"], reports[column]):
        if value:
            votes.setdefault(student_id, value)
    if not votes:
        return fallback
    # Counter preserves insertion order for values with equal counts.
    return Counter(votes.values()).most_common(1)[0][0]


def prepare_data(path: str | Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Return the raw survey with track IDs, the catalog, and student–track links.

    A track is identified by its case- and whitespace-normalized title and
    artist after the two scoped artist corrections. The JSON pair keeps IDs
    stable across row order and makes keys unambiguous even with punctuation.
    Raw answers remain available in the first table to audit conflicting labels.
    """
    # The literal text "None" is a song-language response in this survey.
    submissions = pd.read_csv(
        path, encoding="utf-8-sig", dtype="string", keep_default_na=False, na_values=[""]
    ).rename(columns=SURVEY_COLUMNS)
    submissions = submissions[list(SURVEY_COLUMNS.values())].copy()
    work = submissions[["student_id", "title", "artist", "genre", "era"]].copy()
    for column in work:
        work[column] = work[column].map(_text)
    work["student_id"] = work["student_id"].str.upper()
    if work[["student_id", "title", "artist"]].eq("").any().any():
        raise ValueError("Survey rows need a student ID, song title and artist to identify a preference.")

    track_ids = []
    artists = []
    for title, artist in zip(work["title"], work["artist"]):
        key = (title.casefold(), artist.casefold())
        artist = ARTIST_ALIASES.get(key, artist)
        artists.append(artist)
        track_ids.append(json.dumps([key[0], artist.casefold()], ensure_ascii=False))
    submissions["track_id"] = track_ids
    work["track_id"] = track_ids
    work["artist"] = artists
    work["genre"] = work["genre"].map(lambda genre: GENRE_ALIASES.get(genre.casefold(), genre))
    work["languages"] = submissions["song_language"].map(_language_tags)
    work["submitted_at"] = pd.to_datetime(
        submissions["timestamp"].str.removesuffix(" CST"), format="%Y/%m/%d %I:%M:%S %p"
    )
    # For an identical timestamp, keep order in the provided CSV.
    work = work.sort_values("submitted_at", kind="stable")

    tracks = []
    for track_id, reports in work.groupby("track_id", sort=True):
        first = reports.iloc[0]
        tracks.append({
            "track_id": track_id,
            "title": first["title"],
            "artist": first["artist"],
            "genre": _consensus(reports, "genre", "Unknown"),
            "era": _consensus(reports, "era", "Unknown"),
            "languages": _consensus(reports, "languages", ()),
        })
    catalog = pd.DataFrame(tracks, columns=["track_id", "title", "artist", "genre", "era", "languages"])
    preferences = (
        work[["student_id", "track_id"]].drop_duplicates()
        .sort_values(["student_id", "track_id"]).reset_index(drop=True)
    )
    return submissions, catalog, preferences
