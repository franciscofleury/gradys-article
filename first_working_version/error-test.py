import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Use 'Agg' backend for non-interactive plotting
import matplotlib.pyplot as plt

def plot_error(csv_file, label, output_file):
    df = pd.read_csv(csv_file)
    plt.figure(figsize=(12, 6))
    plt.plot(df['simulation_time'], df['error'], label=label)
    plt.xlabel('Simulation Time')
    plt.ylabel('Error (m)')
    plt.title(f'Error over Time: {label}')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(output_file)
    plt.close()

if __name__ == "__main__":
    # Example usage: plot all four error files
    files = [
        ('leader_error_mobility.csv', 'Leader (Mobility)', 'leader_error_mobility.png'),
        ('leader_error_ardupilot.csv', 'Leader (Ardupilot)', 'leader_error_ardupilot.png'),
        ('follower_error_mobility.csv', 'Follower (Mobility)', 'follower_error_mobility.png'),
        ('follower_error_ardupilot.csv', 'Follower (Ardupilot)', 'follower_error_ardupilot.png'),
    ]
    for csv_file, label, output_file in files:
        try:
            plot_error(csv_file, label, output_file)
            print(f"Saved {output_file}")
        except Exception as e:
            print(f"Failed to plot {csv_file}: {e}")