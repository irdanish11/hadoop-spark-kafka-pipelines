import numpy as np
from scipy.sparse.csr import csr_matrix
from sknetwork.ranking import Closeness


def closeness_centrality(adjacency: csr_matrix) -> np.ndarray:
    closeness = Closeness()
    scores = closeness.fit_transform(adjacency)
    return scores
