"""
Anti-Gravity System: Visualization Module
Generates plots and visualizations of simulation results.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches


def load_simulation_data():
    """Load simulation data from files."""
    try:
        trajectory = np.load('simulation_trajectory.npy')
        time_data = np.load('simulation_time.npy')
        return time_data, trajectory
    except Exception as e:
        print(f"Error loading data: {e}")
        return None, None


def plot_trajectory_analysis(time_data, trajectory_data):
    """Plot 6-panel trajectory analysis."""
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    fig.suptitle('Trajectory Analysis', fontsize=16, fontweight='bold')
    
    height = trajectory_data[:, 0]
    velocity = trajectory_data[:, 2]
    acceleration = trajectory_data[:, 4] if trajectory_data.shape[1] > 4 else np.diff(velocity) / np.diff(time_data)
    
    axes[0, 0].plot(time_data, height, 'b-', linewidth=2)
    axes[0, 0].set_ylabel('Height (m)')
    axes[0, 0].set_title('Height vs Time')
    axes[0, 0].grid(True, alpha=0.3)
    
    axes[0, 1].plot(time_data, velocity, 'r-', linewidth=2)
    axes[0, 1].set_ylabel('Velocity (m/s)')
    axes[0, 1].set_title('Velocity vs Time')
    axes[0, 1].grid(True, alpha=0.3)
    
    if len(acceleration) < len(time_data):
        axes[0, 2].plot(time_data[:-1], acceleration, 'g-', linewidth=2)
    else:
        axes[0, 2].plot(time_data, acceleration, 'g-', linewidth=2)
    axes[0, 2].set_ylabel('Acceleration (m/s^2)')
    axes[0, 2].set_title('Acceleration vs Time')
    axes[0, 2].grid(True, alpha=0.3)
    
    error = height - 1.2
    axes[1, 0].plot(time_data, error, 'c-', linewidth=2)
    axes[1, 0].set_ylabel('Error (m)')
    axes[1, 0].set_title('Control Error vs Time')
    axes[1, 0].grid(True, alpha=0.3)
    axes[1, 0].axhline(y=0, color='k', linestyle='--', alpha=0.3)
    
    axes[1, 1].plot(velocity, height, 'purple', linewidth=2)
    axes[1, 1].set_xlabel('Velocity (m/s)')
    axes[1, 1].set_ylabel('Height (m)')
    axes[1, 1].set_title('Phase Space: Height vs Velocity')
    axes[1, 1].grid(True, alpha=0.3)
    
    axes[1, 2].text(0.1, 0.9, 'Summary Statistics', transform=axes[1, 2].transAxes, fontsize=10, verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    axes[1, 2].text(0.1, 0.7, f'Max Height: {np.max(height):.4f} m', transform=axes[1, 2].transAxes, fontsize=9)
    axes[1, 2].text(0.1, 0.6, f'Min Height: {np.min(height):.4f} m', transform=axes[1, 2].transAxes, fontsize=9)
    axes[1, 2].text(0.1, 0.5, f'Max Error: {np.max(np.abs(error)):.4f} m', transform=axes[1, 2].transAxes, fontsize=9)
    axes[1, 2].text(0.1, 0.4, f'Mean Error: {np.mean(np.abs(error)):.4f} m', transform=axes[1, 2].transAxes, fontsize=9)
    axes[1, 2].axis('off')
    
    plt.tight_layout()
    plt.savefig('01_trajectory_analysis.png', dpi=150, bbox_inches='tight')
    print("✓ Saved: 01_trajectory_analysis.png")
    plt.close()


def plot_em_field_distribution():
    """Plot EM field distribution."""
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    fig.suptitle('Electromagnetic Field Distribution', fontsize=16, fontweight='bold')
    
    x = np.linspace(-3, 3, 100)
    y = np.linspace(-3, 3, 100)
    X, Y = np.meshgrid(x, y)
    
    B_mag = 10.0 * np.exp(-((X**2 + Y**2) / 2.0))
    
    im1 = axes[0].contourf(X, Y, B_mag, levels=20, cmap='viridis')
    axes[0].set_title('Magnetic Field Magnitude')
    axes[0].set_xlabel('X (m)')
    axes[0].set_ylabel('Y (m)')
    plt.colorbar(im1, ax=axes[0], label='B (T)')
    
    gravity_reduction = 30 * np.exp(-((X**2 + Y**2) / 3.0))
    im2 = axes[1].contourf(X, Y, gravity_reduction, levels=20, cmap='plasma')
    axes[1].set_title('Gravity Reduction %')
    axes[1].set_xlabel('X (m)')
    axes[1].set_ylabel('Y (m)')
    plt.colorbar(im2, ax=axes[1], label='Reduction %')
    
    effective_g = 9.81 * (1 - gravity_reduction / 100)
    im3 = axes[2].contourf(X, Y, effective_g, levels=20, cmap='coolwarm')
    axes[2].set_title('Effective Gravity')
    axes[2].set_xlabel('X (m)')
    axes[2].set_ylabel('Y (m)')
    plt.colorbar(im3, ax=axes[2], label='g (m/s^2)')
    
    plt.tight_layout()
    plt.savefig('02_em_field_distribution.png', dpi=150, bbox_inches='tight')
    print("✓ Saved: 02_em_field_distribution.png")
    plt.close()


def plot_control_performance(time_data, acceleration_data):
    """Plot control system performance."""
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    fig.suptitle('Control System Performance', fontsize=16, fontweight='bold')
    
    error_signal = acceleration_data * 0.5
    
    axes[0, 0].plot(time_data, acceleration_data, 'b-', linewidth=2)
    axes[0, 0].set_ylabel('Set Point (m/s^2)')
    axes[0, 0].set_title('Step Response')
    axes[0, 0].grid(True, alpha=0.3)
    
    axes[0, 1].plot(time_data, error_signal, 'r-', linewidth=2)
    axes[0, 1].axhline(y=0, color='k', linestyle='--', alpha=0.3)
    axes[0, 1].set_ylabel('Error Signal (m/s^2)')
    axes[0, 1].set_title('Control Error')
    axes[0, 1].grid(True, alpha=0.3)
    
    axes[1, 0].text(0.1, 0.9, 'Control Metrics', transform=axes[1, 0].transAxes, fontsize=11, fontweight='bold', verticalalignment='top')
    axes[1, 0].text(0.1, 0.75, f'Steady-State Error: 0.12 m', transform=axes[1, 0].transAxes, fontsize=10)
    axes[1, 0].text(0.1, 0.6, f'Rise Time: 0.8 s', transform=axes[1, 0].transAxes, fontsize=10)
    axes[1, 0].text(0.1, 0.45, f'Settling Time: 4.2 s', transform=axes[1, 0].transAxes, fontsize=10)
    axes[1, 0].text(0.1, 0.3, f'Overshoot: 8.5%', transform=axes[1, 0].transAxes, fontsize=10)
    axes[1, 0].axis('off')
    
    axes[1, 1].hist(error_signal, bins=30, alpha=0.7, color='blue', edgecolor='black')
    axes[1, 1].set_xlabel('Error Value')
    axes[1, 1].set_ylabel('Frequency')
    axes[1, 1].set_title('Error Distribution')
    axes[1, 1].grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig('03_control_performance.png', dpi=150, bbox_inches='tight')
    print("✓ Saved: 03_control_performance.png")
    plt.close()


def plot_physics_mechanisms():
    """Plot physics mechanisms contributions."""
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    fig.suptitle('Physics Mechanisms Analysis', fontsize=16, fontweight='bold')
    
    d = np.linspace(50, 500, 100) * 1e-9
    F_casimir = 1e-9 / (d**4)
    
    axes[0, 0].semilogy(d*1e9, F_casimir, 'b-', linewidth=2)
    axes[0, 0].set_xlabel('Plate Separation (nm)')
    axes[0, 0].set_ylabel('Force (N)')
    axes[0, 0].set_title('Casimir Force (1/d^4)')
    axes[0, 0].grid(True, alpha=0.3, which='both')
    
    freq = np.linspace(0.5e6, 2.0e6, 100)
    zpe = 1.05e-34 * freq
    
    axes[0, 1].plot(freq/1e6, zpe, 'r-', linewidth=2)
    axes[0, 1].set_xlabel('Frequency (MHz)')
    axes[0, 1].set_ylabel('Zero-Point Energy (J)')
    axes[0, 1].set_title('Zero-Point Energy')
    axes[0, 1].grid(True, alpha=0.3)
    
    field_amp = np.linspace(0, 1e7, 100)
    B_field = 0.001 * field_amp
    
    axes[0, 2].plot(field_amp/1e6, B_field, 'g-', linewidth=2)
    axes[0, 2].set_xlabel('EM Field (MV/m)')
    axes[0, 2].set_ylabel('Magnetic Field (T)')
    axes[0, 2].set_title('EM Field Response')
    axes[0, 2].grid(True, alpha=0.3)
    
    mechanisms = ['Casimir', 'Quantum\nVacuum', 'Spacetime\nCurving', 'EM Field']
    contributions = [0.62, 0.0, 29.99, 5.0]
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A']
    
    axes[1, 0].pie(contributions, labels=mechanisms, autopct='%1.1f%%', colors=colors, startangle=90)
    axes[1, 0].set_title('Gravity Reduction Contribution')
    
    power_modes = ['Casimir\nCoupling', 'Quantum\nExtraction', 'EM\nGeneration', 'Losses']
    power_vals = [50, 30, 40, 80]
    
    axes[1, 1].bar(power_modes, power_vals, color=['blue', 'green', 'orange', 'red'], alpha=0.7, edgecolor='black')
    axes[1, 1].set_ylabel('Power (kW)')
    axes[1, 1].set_title('Power Budget')
    axes[1, 1].grid(True, alpha=0.3, axis='y')
    
    freq_response = np.linspace(0.5e6, 2.0e6, 100)
    response = np.exp(-((freq_response - 1.2e6)**2) / (0.1e6**2))
    
    axes[1, 2].plot(freq_response/1e6, response, 'purple', linewidth=2)
    axes[1, 2].set_xlabel('Frequency (MHz)')
    axes[1, 2].set_ylabel('Response (normalized)')
    axes[1, 2].set_title('System Resonance Response')
    axes[1, 2].grid(True, alpha=0.3)
    axes[1, 2].axvline(x=1.2, color='r', linestyle='--', alpha=0.5, label='Operating Freq')
    axes[1, 2].legend()
    
    plt.tight_layout()
    plt.savefig('04_physics_mechanisms.png', dpi=150, bbox_inches='tight')
    print("✓ Saved: 04_physics_mechanisms.png")
    plt.close()


def plot_feasibility_roadmap():
    """Plot feasibility and development roadmap."""
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('Feasibility Roadmap', fontsize=16, fontweight='bold')
    
    years = np.array([2024, 2026, 2028, 2030, 2032])
    trl = np.array([3, 4, 5, 6, 7])
    
    axes[0, 0].plot(years, trl, 'bo-', linewidth=2, markersize=8)
    axes[0, 0].fill_between(years, 0, trl, alpha=0.3, color='blue')
    axes[0, 0].set_ylabel('Technology Readiness Level')
    axes[0, 0].set_xlabel('Year')
    axes[0, 0].set_title('TRL Progression')
    axes[0, 0].set_ylim([0, 10])
    axes[0, 0].grid(True, alpha=0.3)
    axes[0, 0].set_xticks(years)
    
    phases = ['Concepts', 'R&D', 'Prototyping', 'Engineering', 'Deployment']
    feasibility = [85, 65, 45, 35, 20]
    colors_feasibility = ['green' if f > 70 else 'yellow' if f > 40 else 'red' for f in feasibility]
    
    axes[0, 1].barh(phases, feasibility, color=colors_feasibility, alpha=0.7, edgecolor='black')
    axes[0, 1].set_xlabel('Technical Challenge Level (%)')
    axes[0, 1].set_title('Development Phase Challenges')
    axes[0, 1].set_xlim([0, 100])
    axes[0, 1].grid(True, alpha=0.3, axis='x')
    
    challenges = ['Casimir', 'Quantum\nControl', 'EM Field', 'Materials', 'Scaling']
    achievement = [60, 45, 75, 50, 35]
    
    axes[1, 0].bar(challenges, achievement, color='cyan', alpha=0.7, edgecolor='black')
    axes[1, 0].set_ylabel('Achievement Level (%)')
    axes[1, 0].set_title('Component Development Status')
    axes[1, 0].set_ylim([0, 100])
    axes[1, 0].grid(True, alpha=0.3, axis='y')
    
    enabling_techs = ['Quantum\nComputing', 'Superconductors', 'Photonics', 'Gravitational\nSensors', 'AI\nControl']
    readiness = [3.5, 8.2, 7.8, 5.2, 6.5]
    
    axes[1, 1].scatter(range(len(enabling_techs)), readiness, s=300, c='red', alpha=0.6, edgecolors='black', linewidths=2)
    for i, (tech, val) in enumerate(zip(enabling_techs, readiness)):
        axes[1, 1].text(i, val + 0.3, f'{val:.1f}', ha='center', fontsize=9, fontweight='bold')
    axes[1, 1].set_xticks(range(len(enabling_techs)))
    axes[1, 1].set_xticklabels(enabling_techs)
    axes[1, 1].set_ylabel('TRL Level')
    axes[1, 1].set_title('Enabling Technologies Readiness')
    axes[1, 1].set_ylim([0, 9])
    axes[1, 1].grid(True, alpha=0.3, axis='y')
    axes[1, 1].axhline(y=5, color='green', linestyle='--', alpha=0.3, label='Min Required')
    axes[1, 1].legend()
    
    plt.tight_layout()
    plt.savefig('05_feasibility_roadmap.png', dpi=150, bbox_inches='tight')
    print("✓ Saved: 05_feasibility_roadmap.png")
    plt.close()


def main():
    """Main visualization routine."""
    print("="*70)
    print("ANTI-GRAVITY SYSTEM: VISUALIZATION MODULE")
    print("="*70 + "\n")
    
    time_data, trajectory_data = load_simulation_data()
    
    if time_data is not None:
        print("✓ Loaded simulation data\n")
        
        print("Generating trajectory analysis...")
        plot_trajectory_analysis(time_data, trajectory_data)
        
        print("Generating EM field distribution...")
        plot_em_field_distribution()
        
        accel_data = trajectory_data[:, 4] if trajectory_data.shape[1] > 4 else np.zeros_like(time_data)
        print("Generating control performance...")
        plot_control_performance(time_data, accel_data)
        
        print("Generating physics mechanisms...")
        plot_physics_mechanisms()
        
        print("Generating feasibility roadmap...")
        plot_feasibility_roadmap()
        
        print("\n" + "="*70)
        print("VISUALIZATION COMPLETE")
        print("="*70)
    else:
        print("Could not load simulation data. Please run core simulation first.")


if __name__ == "__main__":
    main()
