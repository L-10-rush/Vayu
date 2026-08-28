"""
Trains the PM2.5 regression model (AOD + meteorology -> PM2.5).
Target: R^2 ~0.75-0.85 per published India-specific AOD-PM2.5 literature.
Writes a model_versions row + serialized model artifact to ml-pipeline/models/.
"""


def train(feature_table_path: str):
    raise NotImplementedError
