# core/entropy_injector.py
import hashlib
import time
import struct
import os
from typing import List, Dict
import numpy as np

class DistributedEntropyPool:
    """
    Creates a shared quantum entropy pool across all mesh nodes
    S_G = ⨁_{i=1}^{N} Hash(n_i)
    """
    def __init__(self, node_id: str):
        self.node_id = node_id
        self.local_entropy = 0
        self.peer_entropy = {}
        self.global_seed = 0
        self.commitments = {}
        
    def harvest_hardware_entropy(self) -> int:
        """Harvest entropy from multiple hardware sources"""
        try:
            # Thermal noise (CPU temperature)
            thermal = 0
            if os.path.exists("/sys/class/thermal/thermal_zone0/temp"):
                with open("/sys/class/thermal/thermal_zone0/temp", "r") as f:
                    thermal = int(f.read().strip()) / 1000.0
            
            # Timing jitter (high-resolution timer)
            timing = time.time_ns() & 0xFFFFFFFF
            
            # Voltage fluctuations (if available)
            voltage = self._get_battery_voltage() or np.random.random()
            
            # Combine entropy sources
            combined = struct.pack('ffI', thermal, voltage, timing)
            self.local_entropy = int.from_bytes(
                hashlib.sha512(combined).digest()[:8], 'big'
            )
            
            return self.local_entropy
            
        except Exception as e:
            # Fallback to cryptographic PRNG
            return int.from_bytes(os.urandom(8), 'big')
    
    def commit_entropy(self, mesh_manager) -> str:
        """Commit to entropy without revealing it (prevent front-running)"""
        commitment = hashlib.sha256(
            str(self.local_entropy).encode()
        ).hexdigest()
        
        self.commitments[self.node_id] = commitment
        mesh_manager.broadcast(f"ENTROPY_COMMIT:{self.node_id}:{commitment}")
        return commitment
    
    def reveal_entropy(self, mesh_manager):
        """Reveal entropy after all commits received"""
        mesh_manager.broadcast(f"ENTROPY_REVEAL:{self.node_id}:{self.local_entropy}")
    
    def calculate_global_seed(self, peer_reveals: Dict[str, int]) -> int:
        """
        S_G = XOR(Hash(n1), Hash(n2), ..., Hash(nN))
        """
        entropy_pool = [hashlib.sha256(str(v).encode()).digest() 
                       for v in peer_reveals.values()]
        
        # XOR all entropy contributions
        self.global_seed = 0
        for e in entropy_pool:
            e_int = int.from_bytes(e[:8], 'big')
            self.global_seed ^= e_int
        
        return self.global_seed
    
    def _get_battery_voltage(self) -> float:
        """Get battery voltage if available (Android/Termux)"""
        try:
            import subprocess
            import json
            output = subprocess.check_output(['termux-battery-status'])
            data = json.loads(output)
            return float(data.get('voltage', 0)) / 1000.0
        except:
            return None
