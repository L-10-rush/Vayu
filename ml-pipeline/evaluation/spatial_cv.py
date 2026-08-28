"""
GroupKFold cross-validation grouped by station/spatial-cluster (not random
split) so validation reflects true spatial generalization, not spatial
autocorrelation leakage.
"""


def spatial_cross_validate(feature_table_path: str, n_splits: int = 5):
    raise NotImplementedError
