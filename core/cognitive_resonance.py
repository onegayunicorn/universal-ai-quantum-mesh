# core/cognitive_resonance.py
import numpy as np
from typing import Dict, List
import copy

class CognitiveResonance:
    """
    Cross-node weight sharing with coherence-based coupling
    W_i(t+1) = W_i(t) + η·C_i·(W̄(t) - W_i(t))
    """
    def __init__(self, eta: float = 0.012):
        self.eta = eta  # Resonance coupling constant
        self.node_weights = {}
        self.coherence_scores = {}
        
    def calculate_mesh_average(self, weights_dict: Dict[str, np.ndarray]) -> np.ndarray:
        """Calculate weighted average of all node weights"""
        if not weights_dict:
            return None
            
        # Weight by coherence scores
        total_weight = sum(self.coherence_scores.values())
        if total_weight == 0:
            return np.mean(list(weights_dict.values()), axis=0)
        
        weighted_sum = np.zeros_like(next(iter(weights_dict.values())))
        for node_id, weights in weights_dict.items():
            coherence = self.coherence_scores.get(node_id, 1.0)
            weighted_sum += weights * (coherence / total_weight)
        
        return weighted_sum
    
    def resonate_weights(self, node_id: str, local_weights: np.ndarray, 
                        peer_weights: Dict[str, np.ndarray]) -> np.ndarray:
        """
        Apply cognitive resonance to local weights
        """
        if not peer_weights:
            return local_weights
        
        # Calculate mesh average
        all_weights = copy.copy(peer_weights)
        all_weights[node_id] = local_weights
        mesh_avg = self.calculate_mesh_average(all_weights)
        
        # Resonance update
        coherence = self.coherence_scores.get(node_id, 1.0)
        delta = self.eta * coherence * (mesh_avg - local_weights)
        
        return local_weights + delta
