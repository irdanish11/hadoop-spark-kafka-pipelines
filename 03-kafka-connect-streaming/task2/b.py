import numpy as np
from scipy.sparse.csr import csr_matrix
from sknetwork.clustering import Louvain


def louvain_clustering(adjacency: csr_matrix) -> np.ndarray:
    louvain = Louvain()
    labels = louvain.fit_transform(adjacency)
    return labels
