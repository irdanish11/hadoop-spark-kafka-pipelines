from typing import Dict, Union
import numpy as np
from scipy.sparse.csr import csr_matrix
import sknetwork.topology as st
from sknetwork.topology import Triangles, WeisfeilerLehman


Toplogical = Dict[str, Union[np.ndarray, bool, csr_matrix, int, float]]


def topological_analysis(adjacency: csr_matrix) -> Toplogical:
    triangles = Triangles()
    weisfeiler_lehman = WeisfeilerLehman()
    topology = {
        'components': st.get_connected_components(adjacency),
        'connection': st.is_connected(adjacency),
        'giant_component': st.get_largest_connected_component(adjacency),
        'num_triangles': triangles.fit_transform(adjacency),
        'clustering_coef': triangles.clustering_coef_,
        'wl_labels': weisfeiler_lehman.fit_transform(adjacency)
    }
    return topology
