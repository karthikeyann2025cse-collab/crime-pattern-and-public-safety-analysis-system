"""
Anti-Gravity System: Electromagnetic Field Simulation
Advanced 3D electromagnetic field calculations using multicoil arrays.
"""

import numpy as np
from scipy.integrate import quad
from dataclasses import dataclass

MU_0 = 4 * np.pi * 1e-7
EPSILON_0 = 8.854187817e-12
C = 3e8


@dataclass
class CoilConfiguration:
    """Configuration for an electromagnetic coil."""
    radius: float
    position: np.ndarray
    current: float
    turns: int
    phase_offset: float
    frequency: float


class ElectromagneticFieldAnalyzer:
    """Advanced EM field calculations."""
    
    def __init__(self, coil_configs):
        """Initialize with multiple coils."""
        self.coils = coil_configs
        self.num_coils = len(coil_configs)
    
    def magnetic_field_solenoid(self, r, coil):
        """Calculate magnetic field from a solenoid."""
        delta_r = r - coil.position
        rho = np.sqrt(delta_r[0]**2 + delta_r[1]**2)
        z = delta_r[2]
        
        a = coil.radius
        distance = np.sqrt(rho**2 + z**2)
        
        if distance < 0.001:
            return np.zeros(3)
        
        if rho < 1e-10:
            L = 0.1
            z1 = z + L/2
            z2 = z - L/2
            B_z = (MU_0 * coil.turns * coil.current) / (2 * L) * (z1 / np.sqrt(z1**2 + a**2) - z2 / np.sqrt(z2**2 + a**2))
            B_field = np.array([0, 0, B_z])
        else:
            magnetic_moment = coil.turns * coil.current * np.pi * a**2
            m_vec = np.array([0, 0, magnetic_moment])
            r_hat = delta_r / distance
            m_dot_r = np.dot(m_vec, r_hat)
            B_field = (MU_0 / (4 * np.pi * distance**3)) * (3 * m_dot_r * r_hat - m_vec)
        
        phase_factor = np.exp(1j * coil.phase_offset)
        return np.real(B_field * phase_factor.real)
    
    def total_field_at_point(self, r, time=0.0):
        """Calculate total field from all coils with time modulation."""
        total_field = np.zeros(3)
        coherence_sum = 0.0
        
        for coil in self.coils:
            B_i = self.magnetic_field_solenoid(r, coil)
            omega = 2 * np.pi * coil.frequency
            time_factor = np.cos(omega * time + coil.phase_offset)
            total_field += B_i * time_factor
            coherence_sum += time_factor
        
        if self.num_coils > 0:
            coherence = np.abs(coherence_sum) / self.num_coils
        else:
            coherence = 0.0
        
        return total_field, coherence
    
    def field_energy_density(self, field):
        """Calculate magnetic energy density. u = (1/2*mu_0) * B^2"""
        B_magnitude = np.linalg.norm(field)
        u = (B_magnitude**2) / (2 * MU_0)
        return u
    
    def total_field_energy(self, domain_bounds, grid_points=50):
        """Calculate total magnetic field energy in a domain."""
        x = np.linspace(domain_bounds[0, 0], domain_bounds[0, 1], grid_points)
        y = np.linspace(domain_bounds[1, 0], domain_bounds[1, 1], grid_points)
        z = np.linspace(domain_bounds[2, 0], domain_bounds[2, 1], grid_points)
        
        dx = x[1] - x[0] if len(x) > 1 else 1
        dy = y[1] - y[0] if len(y) > 1 else 1
        dz = z[1] - z[0] if len(z) > 1 else 1
        dV = dx * dy * dz
        
        total_energy = 0.0
        
        for xi in x:
            for yi in y:
                for zi in z:
                    r = np.array([xi, yi, zi])
                    B, _ = self.total_field_at_point(r)
                    u = self.field_energy_density(B)
                    total_energy += u * dV
        
        return total_energy


class HarmonicResonanceAnalyzer:
    """Analyzes harmonic resonance modes and frequency response."""
    
    def __init__(self, analyzer):
        """Initialize with EM field analyzer."""
        self.analyzer = analyzer
    
    def frequency_response(self, position, freq_range, num_points=100):
        """Calculate frequency response (transfer function) at a point."""
        frequencies = np.linspace(freq_range[0], freq_range[1], num_points)
        response = np.zeros(num_points)
        
        for i, freq in enumerate(frequencies):
            for coil in self.analyzer.coils:
                coil.frequency = freq
            
            B, coherence = self.analyzer.total_field_at_point(position)
            B_mag = np.linalg.norm(B)
            response[i] = B_mag * coherence
        
        return frequencies, response
    
    def resonance_peaks(self, position, freq_range, num_points=500, peak_threshold=0.5):
        """Identify resonance peaks in frequency response."""
        frequencies, response = self.frequency_response(position, freq_range, num_points)
        response_norm = response / (np.max(response) + 1e-10)
        
        peaks = []
        for i in range(1, len(response_norm) - 1):
            if (response_norm[i] > response_norm[i-1] and 
                response_norm[i] > response_norm[i+1] and
                response_norm[i] > peak_threshold):
                
                f0 = frequencies[i]
                half_max = response_norm[i] / 2
                
                left_idx = i
                while left_idx > 0 and response_norm[left_idx] > half_max:
                    left_idx -= 1
                
                right_idx = i
                while right_idx < len(response_norm) - 1 and response_norm[right_idx] > half_max:
                    right_idx += 1
                
                delta_f = frequencies[right_idx] - frequencies[left_idx]
                Q_factor = f0 / (delta_f + 1e-10)
                
                peaks.append({
                    'frequency': f0,
                    'magnitude': response[i],
                    'Q_factor': Q_factor,
                })
        
        return sorted(peaks, key=lambda x: x['magnitude'], reverse=True)
    
    def harmonic_series(self, base_frequency, num_harmonics=8):
        """Calculate harmonic frequency series."""
        harmonics = np.zeros(num_harmonics)
        for n in range(num_harmonics):
            harmonics[n] = (n + 1) * base_frequency
        return harmonics


class FieldVisualizationHelper:
    """Helper functions for field visualization and analysis."""
    
    @staticmethod
    def create_field_map(analyzer, plane='xy', z_slice=0.0, grid_resolution=100, bounds=5.0):
        """Create 2D field map in specified plane."""
        coords = np.linspace(-bounds, bounds, grid_resolution)
        X, Y = np.meshgrid(coords, coords)
        B_magnitude = np.zeros_like(X)
        
        plane_map = {
            'xy': lambda x, y: np.array([x, y, z_slice]),
            'xz': lambda x, y: np.array([x, z_slice, y]),
            'yz': lambda x, y: np.array([z_slice, x, y]),
        }
        
        if plane not in plane_map:
            plane = 'xy'
        
        coord_func = plane_map[plane]
        
        for i in range(grid_resolution):
            for j in range(grid_resolution):
                r = coord_func(X[i, j], Y[i, j])
                B, _ = analyzer.total_field_at_point(r)
                B_magnitude[i, j] = np.linalg.norm(B)
        
        return X, Y, B_magnitude
    
    @staticmethod
    def field_uniformity_metric(analyzer, region, num_samples=100):
        """Evaluate field uniformity in a region."""
        points = np.random.uniform(region[:, 0], region[:, 1], (num_samples, 3))
        
        B_magnitudes = []
        for point in points:
            B, _ = analyzer.total_field_at_point(point)
            B_magnitudes.append(np.linalg.norm(B))
        
        B_magnitudes = np.array(B_magnitudes)
        
        return {
            'mean_field': np.mean(B_magnitudes),
            'std_dev': np.std(B_magnitudes),
            'uniformity_index': 1.0 - (np.std(B_magnitudes) / (np.mean(B_magnitudes) + 1e-10)),
            'max_field': np.max(B_magnitudes),
            'min_field': np.min(B_magnitudes),
        }


def main():
    """Demonstrate EM field calculations for anti-gravity system."""
    print("="*70)
    print("ANTI-GRAVITY SYSTEM: ELECTROMAGNETIC FIELD ANALYSIS")
    print("="*70 + "\n")
    
    coil_configs = []
    num_coils = 8
    radius = 1.5
    
    for i in range(num_coils):
        angle = 2 * np.pi * i / num_coils
        x = radius * np.cos(angle)
        y = radius * np.sin(angle)
        z = 1.0 + 0.5 * (i % 2)
        
        coil = CoilConfiguration(
            radius=0.2,
            position=np.array([x, y, z]),
            current=1000.0,
            turns=100,
            phase_offset=2 * np.pi * i / num_coils,
            frequency=1.2e6
        )
        coil_configs.append(coil)
    
    print("COIL CONFIGURATION")
    print("-" * 70)
    print(f"Number of coils: {num_coils}")
    print(f"Operating frequency: {coil_configs[0].frequency/1e6:.2f} MHz")
    print()
    
    analyzer = ElectromagneticFieldAnalyzer(coil_configs)
    
    print("FIELD CALCULATIONS")
    print("-" * 70)
    center = np.array([0.0, 0.0, 1.0])
    B_center, coherence_center = analyzer.total_field_at_point(center)
    B_center_mag = np.linalg.norm(B_center)
    
    print(f"Position: {center}")
    print(f"Magnetic field magnitude: {B_center_mag:.4f} T")
    print(f"Coherence factor: {coherence_center:.4f}")
    print()
    
    print("FIELD ENERGY")
    print("-" * 70)
    domain = np.array([[-3, 3], [-3, 3], [0, 2]])
    energy = analyzer.total_field_energy(domain, grid_points=20)
    print(f"Total field energy in domain: {energy:.6e} J")
    print()
    
    print("HARMONIC RESONANCE ANALYSIS")
    print("-" * 70)
    analyzer_res = HarmonicResonanceAnalyzer(analyzer)
    freq_range = (1.0e6, 2.0e6)
    peaks = analyzer_res.resonance_peaks(center, freq_range, num_points=200)
    
    print(f"Top resonance peaks:")
    for i, peak in enumerate(peaks[:3]):
        print(f"  {i+1}. Freq: {peak['frequency']/1e6:.4f} MHz, Q-factor: {peak['Q_factor']:.1f}")
    print()
    
    print("="*70)
    print("EM FIELD ANALYSIS COMPLETE")
    print("="*70)


if __name__ == "__main__":
    main()
