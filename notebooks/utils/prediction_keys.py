"""Align saved predictions to player-games."""

KEYS = ["PLAYER_ID", "Game_ID"]


def align_predictions(data, predictions, *, require_complete=True):
    """Return matching prediction rows in dataset order."""
    expected = data[KEYS].copy()
    if expected.duplicated().any() or expected.isna().any().any():
        raise ValueError("Missing or duplicate player-game keys in dataset")
    if predictions[KEYS].isna().any().any():
        raise ValueError("Missing player-game keys in predictions")

    aligned = expected.merge(
        predictions, on=KEYS, how="outer", validate="one_to_one",
        indicator=True, sort=False,
    )
    if require_complete and (aligned["_merge"] != "both").any():
        raise ValueError("Saved predictions do not match the dataset's player-games")

    matched = aligned[aligned["_merge"] == "both"].drop(columns="_merge")
    return expected.merge(matched, on=KEYS, how="inner", validate="one_to_one")
