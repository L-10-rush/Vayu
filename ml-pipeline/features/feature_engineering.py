"""
Joins AOD + meteorology + ground-truth station readings into the
model-ready feature table (per docs/ARCHITECTURE.md ML section).
"""


def build_feature_table(date: str, city_bbox: tuple[float, float, float, float]):
    raise NotImplementedError
