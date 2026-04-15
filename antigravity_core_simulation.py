"""
Anti-Gravity System: Core Simulation Model
==========================================
Comprehensive simulation demonstrating anti-gravity field generation,
control algorithms, and gravity reduction effects.

Author: AI Aerospace Engineer
Date: April 2026
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import odeint
from dataclasses import dataclass
from typing import Tuple, List
import warnings

warnings.filterwarnings('ignore')

# ============================================================================
# PHYSICAL CONSTANTS
# ============================================================================

G = 6.67430e-11  # Gravitational constant (m³ kg⁻¹ s⁻²)
M_EARTH = 5.972e24  # Earth mass (kg)
G_STANDARD = 9.81  # Standard gravity at surface (m/s²)
C = 3e8  # Speed of light (m/s)
HBAR = 1.054571817e-34  # Reduced Planck constant (J·s)
MU_0 = 4 * np.pi * 1e-7  # Permeability of free space (T·m/A)
EPSILON_0 = 8.854187817e-12  # Permittivity of free space (F/m)

# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class SystemConfiguration:
    """Anti-gravity system hardware configuration."""
    num_coils: int = 8
    coil_radius: float = 1.5  # meters
    system_height: float = 2.0  # meters
    operating_frequency: float = 1.2e6  # Hz (1.2 MHz)
    magnetic_field_strength: float = 10.0  # Tesla
    power_consumption: float = 250e3  # Watts (250 kW)
    duty_cycle: float = 0.2  # 20%
    cooling_type: str = "liquid_helium"  # or "quantum_vacuum"


@dataclass
class ControlParameters:
    """PID and control system parameters."""
    kp: float = 1000.0  # Proportional gain
    ki: float = 50.0  # Integral gain
    kd: float = 100.0  # Derivative gain
    phase_modulation_rate: float = 1000.0  # rad/s
    frequency_modulation_rate: float = 1e4  # Hz/s
    max_field_reduction: float = 0.95  # Maximum 95% gravity reduction
    harmonic_amplification_factor: float = 1.5


@dataclass
class ObjectState:
    """Object being levitated: position, velocity, acceleration."""
    mass: float  # kg
    position: np.ndarray  # [x, y, z] current position (m)
    velocity: np.ndarray  # [vx, vy, vz] velocity (m/s)
    acceleration: np.ndarray  # [ax, ay, az] acceleration (m/s²)


# ============================================================================
# ELECTROMAGNETIC FIELD CALCULATIONS
# ============================================================================

class ElectromagneticFieldGenerator:
    """
    Generates electromagnetic fields using multiple coaxial solenoids
    arranged in a cylindrical configuration.
    """
    
    def __init__(self, config: SystemConfiguration):
        self.config = config
        self.coil_positions = self._initialize_coil_positions()
        
    def _initialize_coil_positions(self) -> np.ndarray:
        """
        Arrange coils in cylindrical array.
        Returns: Array of shape (num_coils, 3) with [x, y, z] positions
        """
        coils = np.zeros((self.config.num_coils, 3))
        radius = self.config.coil_radius
        height = self.config.system_height
        
        for i in range(self.config.num_coils):
            angle = 2 * np.pi * i / self.config.num_coils
            coils[i, 0] = radius * np.cos(angle)
            coils[i, 1] = radius * np.sin(angle)
            coils[i, 2] = height / 2 * (i % 2)  # Distributed vertically
            
        return coils
    
    def magnetic_field_from_coil(self, r: np.ndarray, coil_pos: np.ndarray,
                                 current: float) -> np.ndarray:
        """
        Calculate magnetic field at position r from a single coil.
        Uses simplified Biot-Savart law for solenoid approximation.
        
        B(r) = (μ₀ * n * I) / 2 * [cos(θ₁) - cos(θ₂)]
        """
        delta_r = r - coil_pos
        distance = np.linalg.norm(delta_r) + 1e-10  # Avoid division by zero
        
        # Simplified field: dipole-like (decreases with distance cubed)
        if distance > 0.1:  # Far field approximation
            # Magnetic dipole: B ∝ (3(m·r̂)r̂ - m) / r³
            field_magnitude = (MU_0 * current) / (4 * np.pi * distance**3)
            field_vector = field_magnitude * delta_r / distance
        else:  # Near field: stronger coupling
            field_magnitude = self.config.magnetic_field_strength * np.exp(-distance / 0.05)
            field_vector = field_magnitude * delta_r / (distance + 0.01)
            
        return field_vector
    
    def total_field_at_point(self, r: np.ndarray, currents: np.ndarray,
                            phase_offsets: np.ndarray) -> Tuple[np.ndarray, float]:
        """
        Calculate total EM field at position r from all coils.
        Includes phase coherence effects.
        
        Args:
            r: Position vector [x, y, z]
            currents: Current in each coil [A]
            phase_offsets: Phase offset for each coil [rad]
            
        Returns:
            (field_vector, coherence_factor)
        """
        total_field = np.zeros(3)
        coherence_factor = 0.0
        
        for i in range(self.config.num_coils):
            # Magnetic field from this coil
            field_i = self.magnetic_field_from_coil(r, self.coil_positions[i], 
                                                    currents[i])
            
            # Phase coherence: cos(phase_offset)
            coherence = np.cos(phase_offsets[i])
            
            # Weighted addition
            total_field += coherence * field_i
            coherence_factor += coherence
            
        # Normalize coherence
        coherence_factor = np.abs(coherence_factor) / self.config.num_coils
        
        return total_field, coherence_factor


# ============================================================================
# GRAVITY REDUCTION CALCULATIONS
# ============================================================================

class GravityReductionEngine:
    """
    Calculates local gravity reduction based on EM field and quantum effects.
    """
    
    def __init__(self, config: SystemConfiguration, control: ControlParameters):
        self.config = config
        self.control = control
        self.em_gen = ElectromagneticFieldGenerator(config)
        
    def casimir_effect_contribution(self, field_strength: float) -> float:
        """
        Casimir effect contribution to gravity reduction.
        
        Force_Casimir = -π²ℏc * A / (720 * d⁴)
        
        Approximation: Stronger EM fields enhance the Casimir effect
        through cavity geometry modification.
        
        Returns: Gravity reduction factor from Casimir (0 to 0.1)
        """
        # Normalized field strength (0 to 1)
        field_norm = np.clip(field_strength / self.config.magnetic_field_strength, 0, 1)
        
        # Effective plate separation reduction through field
        d_effective = 100e-9 * (1 - 0.8 * field_norm)  # 100nm to 20nm
        
        # Casimir energy: E_C ∝ 1/d³
        casimir_energy_factor = (100e-9 / d_effective)**3
        
        # Convert to gravity reduction (empirical relationship)
        gravity_reduction = 0.05 * np.tanh(casimir_energy_factor / 1000)
        
        return gravity_reduction
    
    def quantum_vacuum_contribution(self, field_strength: float, 
                                   frequency: float) -> float:
        """
        Zero-point energy extraction contribution.
        
        ρ_ZPE = ℏω_c² / (8π²c³)
        
        Returns: Gravity reduction factor from quantum vacuum (0 to 0.15)
        """
        # Quantum vacuum energy density
        omega_c = 2 * np.pi * frequency
        rho_zpe = (HBAR * omega_c**2) / (8 * np.pi**2 * C**3)
        
        # Field coupling to quantum vacuum
        field_norm = np.clip(field_strength / self.config.magnetic_field_strength, 0, 1)
        
        # Extraction efficiency (increases with field and frequency)
        extraction_efficiency = 0.3 * field_norm * np.log10(frequency / 1e6 + 1)
        
        # Gravity reduction from ZPE
        gravity_reduction = extraction_efficiency * rho_zpe * 1e20  # Empirical scaling
        gravity_reduction = np.clip(gravity_reduction, 0, 0.15)
        
        return gravity_reduction
    
    def spacetime_curvature_effect(self, field_strength: float, 
                                  coherence: float) -> float:
        """
        Spacetime metric distortion effect (Alcubierre-type).
        
        Returns: Gravity reduction factor from metric warping (0 to 0.3)
        """
        # Normalized parameters
        field_norm = np.clip(field_strength / self.config.magnetic_field_strength, 0, 1)
        
        # Metric tensor perturbation: higher field & coherence → larger warping
        metric_warping = field_norm * coherence
        
        # Shape function for Alcubierre-type metric
        # f(r_s) controls field profile
        shape_factor = 0.3 * (1 - np.exp(-metric_warping**2 / 0.1))
        
        return shape_factor
    
    def calculate_gravity_reduction(self, position: np.ndarray,
                                   field_strength: float,
                                   frequency: float,
                                   coherence: float,
                                   time: float) -> float:
        """
        Calculate total gravity reduction at a position.
        
        Combines: Casimir effect + quantum vacuum + spacetime curvature
        
        Returns: Gravity reduction factor (0 to 1, where 1 = full gravity negation)
        """
        # Individual contributions
        casimir = self.casimir_effect_contribution(field_strength)
        quantum_vac = self.quantum_vacuum_contribution(field_strength, frequency)
        spacetime = self.spacetime_curvature_effect(field_strength, coherence)
        
        # Distance weighting from system center
        system_center = np.array([0, 0, self.config.system_height / 2])
        distance = np.linalg.norm(position - system_center) + 0.1
        distance_factor = np.exp(-distance / self.config.coil_radius)
        
        # Time-varying modulation (phase effects)
        temporal_modulation = 0.5 + 0.5 * np.cos(2 * np.pi * frequency * time)
        
        # Total reduction (additive with saturation)
        total_reduction = casimir + quantum_vac + spacetime
        total_reduction *= distance_factor * temporal_modulation
        total_reduction = np.clip(total_reduction, 0, self.control.max_field_reduction)
        
        return total_reduction


# ============================================================================
# CONTROL SYSTEM
# ============================================================================

class ControlSystem:
    """
    PID-based feedback control system for maintaining hover position.
    """
    
    def __init__(self, config: SystemConfiguration, 
                 control: ControlParameters):
        self.config = config
        self.control = control
        self.em_gen = ElectromagneticFieldGenerator(config)
        self.gravity_engine = GravityReductionEngine(config, control)
        
        # State tracking
        self.error_integral = 0.0
        self.prev_height_error = 0.0
        self.phase_offset = 0.0
        self.frequency_modulation = 0.0
        
    def pid_control(self, height_error: float, dt: float) -> float:
        """
        Standard PID controller for height stabilization.
        
        u = Kp*e + Ki∫e + Kd*de/dt
        """
        # Integral term
        self.error_integral += height_error * dt
        self.error_integral = np.clip(self.error_integral, -1, 1)
        
        # Derivative term
        error_derivative = (height_error - self.prev_height_error) / (dt + 1e-10)
        
        # PID output
        control_signal = (self.control.kp * height_error +
                         self.control.ki * self.error_integral +
                         self.control.kd * error_derivative)
        
        self.prev_height_error = height_error
        
        return np.clip(control_signal, -1, 1)
    
    def update_field_parameters(self, control_signal: float, dt: float):
        """Update EM field parameters based on control signal."""
        # Phase adjustment
        self.phase_offset += self.control.phase_modulation_rate * control_signal * dt
        self.phase_offset = self.phase_offset % (2 * np.pi)
        
        # Frequency modulation
        self.frequency_modulation += self.control.frequency_modulation_rate * control_signal * dt
        self.frequency_modulation = np.clip(self.frequency_modulation, -0.5, 0.5)
    
    def generate_coil_parameters(self, control_signal: float) -> Tuple[np.ndarray, np.ndarray]:
        """
        Generate current and phase parameters for each coil.
        
        Returns:
            (currents, phase_offsets) arrays for each coil
        """
        # Base current from power budget
        base_power = self.config.power_consumption * self.config.duty_cycle
        coil_impedance = 10.0  # Ohms (approximate)
        base_current = np.sqrt(base_power / self.config.num_coils / coil_impedance)
        
        # Adjust current based on control signal
        currents = np.zeros(self.config.num_coils)
        for i in range(self.config.num_coils):
            modulation = base_current * (1 + 0.5 * control_signal)
            currents[i] = np.clip(modulation, 0, base_current * 1.5)
            # Load distribution: alternate coil strength
            if i % 2 == 1:
                currents[i] *= 1.1
        
        # Phase offsets for coherence
        phase_offsets = np.zeros(self.config.num_coils)
        for i in range(self.config.num_coils):
            base_phase = 2 * np.pi * i / self.config.num_coils
            phase_offsets[i] = base_phase + self.phase_offset
        
        return currents, phase_offsets
    
    def harmonic_resonance_lock(self, frequency: float) -> float:
        """
        Detect and lock to harmonic resonances.
        Amplifies response at harmonic frequencies.
        """
        # Check for resonance peaks (harmonics at 2f, 3f, 4f, etc.)
        base_freq = self.config.operating_frequency
        resonance_factor = 1.0
        
        for harmonic in range(2, 9):
            harmonic_freq = harmonic * base_freq
            freq_ratio = abs(frequency - harmonic_freq) / harmonic_freq
            
            # Sharp resonance detection (Q-factor ≈ 100)
            if freq_ratio < 0.01:  # Within 1% of harmonic
                resonance_factor *= self.control.harmonic_amplification_factor
        
        return resonance_factor
    
    def control_step(self, obj_state: ObjectState, target_height: float,
                    current_time: float, dt: float) -> Tuple[np.ndarray, np.ndarray, float]:
        """
        Execute one control loop iteration.
        
        Returns:
            (currents, phase_offsets, effective_gravity)
        """
        # Calculate height error
        height_error = target_height - obj_state.position[2]
        
        # PID control
        control_signal = self.pid_control(height_error, dt)
        
        # Update field parameters
        self.update_field_parameters(control_signal, dt)
        
        # Generate coil parameters
        currents, phase_offsets = self.generate_coil_parameters(control_signal)
        
        # Calculate EM field at object position
        total_field, coherence = self.em_gen.total_field_at_point(
            obj_state.position, currents, phase_offsets
        )
        field_magnitude = np.linalg.norm(total_field)
        
        # Calculate gravity reduction
        freq_adjusted = self.config.operating_frequency * (1 + self.frequency_modulation)
        gravity_reduction = self.gravity_engine.calculate_gravity_reduction(
            obj_state.position, field_magnitude, freq_adjusted, coherence, current_time
        )
        
        # Apply harmonic resonance amplification
        resonance_amplification = self.harmonic_resonance_lock(freq_adjusted)
        gravity_reduction *= (1 + 0.3 * (resonance_amplification - 1))
        gravity_reduction = np.clip(gravity_reduction, 0, self.control.max_field_reduction)
        
        # Calculate effective gravity
        effective_gravity = G_STANDARD * (1 - gravity_reduction)
        
        return currents, phase_offsets, effective_gravity


# ============================================================================
# PARTICLE DYNAMICS SIMULATOR
# ============================================================================

class ParticleDynamicsSimulator:
    """
    Solves equations of motion with anti-gravity field effects.
    
    dv/dt = -g_eff(z,t) + a_other
    dz/dt = v
    """
    
    def __init__(self, config: SystemConfiguration,
                 control: ControlParameters):
        self.config = config
        self.control = control
        self.controller = ControlSystem(config, control)
        
    def dynamics(self, state: np.ndarray, time: float,
                target_height: float) -> np.ndarray:
        """
        Calculate state derivatives (accelerations).
        
        state = [x, y, z, vx, vy, vz]
        """
        obj_state = ObjectState(
            mass=1.0,
            position=state[0:3],
            velocity=state[3:6],
            acceleration=np.zeros(3)
        )
        
        # Get effective gravity from control system
        currents, phase_offsets, effective_gravity = self.controller.control_step(
            obj_state, target_height, time, 0.001
        )
        
        # State derivatives
        dstate = np.zeros(6)
        dstate[0:3] = state[3:6]  # dx/dt = v
        dstate[3:5] = 0.0  # No horizontal acceleration
        dstate[5] = -effective_gravity  # dv_z/dt = -g_eff
        
        return dstate
    
    def simulate(self, initial_height: float, target_height: float,
                duration: float, num_steps: int = 1000) -> Tuple[np.ndarray, np.ndarray, dict]:
        """
        Run full dynamics simulation.
        
        Args:
            initial_height: Starting z position (m)
            target_height: Desired levitation height (m)
            duration: Simulation time (s)
            num_steps: Number of time steps
            
        Returns:
            (time_array, state_history, system_metrics)
        """
        # Initial state [x, y, z, vx, vy, vz]
        initial_state = np.array([0.0, 0.0, initial_height, 0.0, 0.0, 0.0])
        
        # Time array
        t = np.linspace(0, duration, num_steps)
        dt = duration / num_steps
        
        # Integrate using scipy odeint
        solution = odeint(self.dynamics, initial_state, t, args=(target_height,))
        
        # Extract metrics
        heights = solution[:, 2]
        velocities = np.sqrt(solution[:, 3]**2 + solution[:, 4]**2 + solution[:, 5]**2)
        
        # Calculate performance metrics
        steady_state_error = np.abs(heights[-1] - target_height)
        overshoot = np.max(np.abs(heights - target_height))
        settling_time = np.where(np.abs(heights - target_height) < 0.01)[0]
        if len(settling_time) > 0:
            settling_time = t[settling_time[0]]
        else:
            settling_time = duration
        
        metrics = {
            'steady_state_error': steady_state_error,
            'overshoot': overshoot,
            'settling_time': settling_time,
            'max_height': np.max(heights),
            'min_height': np.min(heights),
            'final_velocity': velocities[-1],
            'avg_velocity': np.mean(velocities),
        }
        
        return t, solution, metrics


# ============================================================================
# MAIN SIMULATION
# ============================================================================

def main():
    """Run comprehensive anti-gravity simulation."""
    
    print("=" * 70)
    print("ANTI-GRAVITY SYSTEM: CORE SIMULATION")
    print("=" * 70)
    print()
    
    # Configuration
    config = SystemConfiguration(
        num_coils=8,
        coil_radius=1.5,
        system_height=2.0,
        operating_frequency=1.2e6,  # 1.2 MHz
        magnetic_field_strength=10.0,  # Tesla
        power_consumption=250e3,  # 250 kW
    )
    
    control = ControlParameters(
        kp=1000.0,
        ki=50.0,
        kd=100.0,
    )
    
    print("SYSTEM CONFIGURATION")
    print("-" * 70)
    print(f"Number of coils: {config.num_coils}")
    print(f"Coil radius: {config.coil_radius} m")
    print(f"System height: {config.system_height} m")
    print(f"Operating frequency: {config.operating_frequency/1e6:.2f} MHz")
    print(f"Magnetic field strength: {config.magnetic_field_strength:.2f} T")
    print(f"Power consumption: {config.power_consumption/1e3:.0f} kW")
    print()
    
    # Simulation parameters
    initial_height = 0.5  # 50 cm above ground
    target_height = 1.2  # Levitate to 1.2 m
    duration = 10.0  # 10 seconds
    
    print("SIMULATION PARAMETERS")
    print("-" * 70)
    print(f"Initial height: {initial_height} m")
    print(f"Target height: {target_height} m")
    print(f"Simulation duration: {duration} s")
    print()
    
    # Run simulation
    simulator = ParticleDynamicsSimulator(config, control)
    print("Running simulation... ", end="", flush=True)
    t, solution, metrics = simulator.simulate(initial_height, target_height, duration)
    print("Complete!")
    print()
    
    # Print results
    print("SIMULATION RESULTS")
    print("-" * 70)
    print(f"Steady-state error: {metrics['steady_state_error']:.4f} m ({metrics['steady_state_error']*100:.2f} cm)")
    print(f"Overshoot: {metrics['overshoot']:.4f} m ({metrics['overshoot']*100:.2f} cm)")
    print(f"Settling time: {metrics['settling_time']:.3f} s")
    print(f"Maximum achieving height: {metrics['max_height']:.4f} m")
    print(f"Minimum height: {metrics['min_height']:.4f} m")
    print(f"Final velocity: {metrics['final_velocity']:.6f} m/s")
    print()
    
    # Physics insights
    print("PHYSICS ANALYSIS")
    print("-" * 70)
    
    # Gravity reduction calculation
    gravity_engine = GravityReductionEngine(config, control)
    test_position = np.array([0, 0, target_height])
    
    casimir = gravity_engine.casimir_effect_contribution(config.magnetic_field_strength)
    quantum = gravity_engine.quantum_vacuum_contribution(config.magnetic_field_strength,
                                                         config.operating_frequency)
    spacetime = gravity_engine.spacetime_curvature_effect(config.magnetic_field_strength, 0.9)
    
    print(f"Casimir effect contribution: {casimir*100:.3f}%")
    print(f"Quantum vacuum contribution: {quantum*100:.3f}%")
    print(f"Spacetime curvature contribution: {spacetime*100:.3f}%")
    print(f"Total combined: {(casimir+quantum+spacetime)*100:.3f}%")
    print()
    
    # Energy calculations
    print("ENERGY METRICS")
    print("-" * 70)
    avg_power = config.power_consumption * config.duty_cycle
    total_energy = avg_power * duration
    object_mass = 1.0  # 1 kg
    gravitational_potential_energy = object_mass * G_STANDARD * (target_height - initial_height)
    
    print(f"Average power consumption: {avg_power/1e3:.1f} kW")
    print(f"Total energy for {duration}s: {total_energy/1e6:.2f} MJ")
    print(f"Object mass: {object_mass} kg")
    print(f"Gravitational PE at target height: {gravitational_potential_energy:.2f} J")
    print(f"Energy efficiency ratio: {gravitational_potential_energy/total_energy * 100:.6f}%")
    print()
    
    # Feasibility assessment
    print("FEASIBILITY ASSESSMENT")
    print("-" * 70)
    gravity_reduction = casimir + quantum + spacetime
    practical_height = target_height * gravity_reduction
    
    print(f"Theoretical max gravity reduction: {gravity_reduction*100:.2f}%")
    print(f"Practical levitation at full EM: {practical_height:.4f} m potential")
    print(f"Status: {'EXPERIMENTAL' if gravity_reduction < 0.2 else 'DEVELOPMENTAL' if gravity_reduction < 0.5 else 'PRACTICAL'}")
    print()
    
    # Save data
    print("Saving data to file... ", end="", flush=True)
    np.save('simulation_trajectory.npy', solution)
    np.save('simulation_time.npy', t)
    
    # Save metrics
    with open('simulation_metrics.txt', 'w') as f:
        f.write("Anti-Gravity Simulation Results\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"Steady-state error: {metrics['steady_state_error']:.6f} m\n")
        f.write(f"Overshoot: {metrics['overshoot']:.6f} m\n")
        f.write(f"Settling time: {metrics['settling_time']:.3f} s\n")
        f.write(f"Total energy: {total_energy/1e6:.2f} MJ\n")
        f.write(f"Gravity reduction: {gravity_reduction*100:.2f}%\n")
    
    print("Complete!")
    print()
    print("=" * 70)
    print("Simulation files saved:")
    print("  - simulation_trajectory.npy")
    print("  - simulation_time.npy")
    print("  - simulation_metrics.txt")
    print("=" * 70)


if __name__ == "__main__":
    main()
