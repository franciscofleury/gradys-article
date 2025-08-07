import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Use 'Agg' backend for non-interactive plotting
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np # Import numpy for numerical operations
import sys
 

# Function to extract coordinates from the 'position' column
def extract_coordinates(position_str):
    if isinstance(position_str, str):
        try:
            # Attempt to extract coordinates assuming a tuple-like string format
            coordinates = eval(position_str)  # Use eval carefully, only if trusted data
            if isinstance(coordinates, tuple) and len(coordinates) == 3:
                return coordinates
            else:
                return (np.nan, np.nan, np.nan)
        except (SyntaxError, ValueError, TypeError):  # Handle errors like invalid string format
            return (np.nan, np.nan, np.nan)
    elif pd.isna(position_str):
        return (np.nan, np.nan, np.nan)
    else:
        return (np.nan, np.nan, np.nan)

class GraphMaker():
    def __init__(self):
        self.df_tracked_follower_mobility = None
        self.df_tracked_leader_mobility = None
        self.df_tracked_follower_ardupilot = None
        self.df_tracked_leader_ardupilot = None


    def read_csv(self, follower_mobility_file, leader_mobility_file, follower_ardupilot_file, leader_ardupilot_file):
        try:
            print("Reading CSV files...")
            self.df_tracked_follower_mobility = pd.read_csv(follower_mobility_file)
            self.df_tracked_leader_mobility = pd.read_csv(leader_mobility_file)

            self.df_tracked_follower_ardupilot = pd.read_csv(follower_ardupilot_file)
            self.df_tracked_leader_ardupilot = pd.read_csv(leader_ardupilot_file)
            


        except FileNotFoundError:
            print("One or more CSV files not found.")

        except Exception as e:
            print(f"An error occurred: {e}")
    
    def print_dataframes_info(self):
        # Summary statistics for each dataframe

        print("Follower Mobility DataFrame Info:")
        print(self.df_tracked_follower_mobility.head())
        print(self.df_tracked_follower_mobility.describe())
        print(self.df_tracked_follower_mobility.info())
        print("\nFirst 10 values of 'position' column in df_tracked_follower:")
        print(self.df_tracked_follower_mobility['position'].head(10))
        print("Leader Mobility DataFrame Info:")
        print(self.df_tracked_leader_mobility.head())
        print(self.df_tracked_leader_mobility.describe())
        print(self.df_tracked_leader_mobility.info())
        print("\nFirst 10 values of 'position' column in df_tracked_leader:")
        print(self.df_tracked_leader_mobility['position'].head(10))

        print("Follower Ardupilot DataFrame Info:")
        print(self.df_tracked_follower_ardupilot.head())
        print(self.df_tracked_follower_ardupilot.describe())
        print(self.df_tracked_follower_ardupilot.info())
        print("\nFirst 10 values of 'position' column in df_tracked_follower:")
        print(self.df_tracked_follower_ardupilot['position'].head(10))
        print("Leader Ardupilot DataFrame Info:")
        print(self.df_tracked_leader_ardupilot.head())
        print(self.df_tracked_leader_ardupilot.describe())
        print(self.df_tracked_leader_ardupilot.info())
        print("\nFirst 10 values of 'position' column in df_tracked_leader:")
        print(self.df_tracked_leader_ardupilot['position'].head(10))

        # Examine the 'position' column in df_tracked_follower and df_tracked_leader

    def _build_tracked_dataframes(self):
        # Apply the function to extract coordinates
        self.df_tracked_follower_mobility[['x_follower', 'y_follower', 'z_follower']] = self.df_tracked_follower_mobility['position'].apply(lambda x: pd.Series(extract_coordinates(x)))
        self.df_tracked_leader_mobility[['x_leader', 'y_leader', 'z_leader']] = self.df_tracked_leader_mobility['position'].apply(lambda x: pd.Series(extract_coordinates(x)))

        self.df_tracked_follower_ardupilot[['x_follower', 'y_follower', 'z_follower']] = self.df_tracked_follower_ardupilot['position'].apply(lambda x: pd.Series(extract_coordinates(x)))
        self.df_tracked_leader_ardupilot[['x_leader', 'y_leader', 'z_leader']] = self.df_tracked_leader_ardupilot['position'].apply(lambda x: pd.Series(extract_coordinates(x)))
    
    def _build_error_dataframes(self):
        # --- Leader Error: Actual vs Ideal Position ---
        # Assume ideal leader position is a function of time (straight line to (0,0,50) at constant speed)
        def ideal_leader_position(sim_time, start_pos):
            # Linear interpolation between start_pos and end_pos
            velocity = 5 # m/s
            return (start_pos[0], start_pos[1] + velocity * sim_time, start_pos[2])

        # Get start and end positions for leader
        leader_start_pos = self.df_tracked_leader_mobility[['x_leader', 'y_leader', 'z_leader']].iloc[0].values
        leader_end_pos = np.array([0, 0, 50])
        total_time = self.df_tracked_leader_mobility['simulation_time'].iloc[-1] - self.df_tracked_leader_mobility['simulation_time'].iloc[0]

        # Build error dataframe for leader (Mobility)
        leader_errors = []
        for idx, row in self.df_tracked_leader_mobility.iterrows():
            sim_time = row['simulation_time'] - self.df_tracked_leader_mobility['simulation_time'].iloc[0]
            ideal_pos = ideal_leader_position(sim_time,leader_start_pos)
            actual_pos = (row['x_leader'], row['y_leader'], row['z_leader'])
            error = np.linalg.norm(np.array(actual_pos) - np.array(ideal_pos))
            leader_errors.append({
                'simulation_time': row['simulation_time'],
                'x_actual': actual_pos[0],
                'y_actual': actual_pos[1],
                'z_actual': actual_pos[2],
                'x_ideal': ideal_pos[0],
                'y_ideal': ideal_pos[1],
                'z_ideal': ideal_pos[2],
                'error': error
            })
        df_leader_error = pd.DataFrame(leader_errors)
        df_leader_error.to_csv('leader_error_mobility.csv', index=False)

        # Repeat for Ardupilot leader
        leader_start_pos_ard = self.df_tracked_leader_ardupilot[['x_leader', 'y_leader', 'z_leader']].iloc[0].values
        total_time_ard = self.df_tracked_leader_ardupilot['simulation_time'].iloc[-1] - self.df_tracked_leader_ardupilot['simulation_time'].iloc[0]
        leader_errors_ard = []
        for idx, row in self.df_tracked_leader_ardupilot.iterrows():
            sim_time = row['simulation_time'] - self.df_tracked_leader_ardupilot['simulation_time'].iloc[0]
            ideal_pos = ideal_leader_position(sim_time, leader_start_pos_ard)
            actual_pos = (row['x_leader'], row['y_leader'], row['z_leader'])
            error = np.linalg.norm(np.array(actual_pos) - np.array(ideal_pos))
            leader_errors_ard.append({
                'simulation_time': row['simulation_time'],
                'x_actual': actual_pos[0],
                'y_actual': actual_pos[1],
                'z_actual': actual_pos[2],
                'x_ideal': ideal_pos[0],
                'y_ideal': ideal_pos[1],
                'z_ideal': ideal_pos[2],
                'error': error
            })
        df_leader_error_ard = pd.DataFrame(leader_errors_ard)
        df_leader_error_ard.to_csv('leader_error_ardupilot.csv', index=False)

        # --- Follower Error: Follower vs Leader Position ---
        # For Mobility
        follower_errors = []
        for idx, row in self.merged_df_mobility.iterrows():
            follower_pos = np.array([row['x_follower'], row['y_follower'], row['z_follower']])
            leader_pos = np.array([row['x_leader'], row['y_leader'], row['z_leader']])
            error = np.linalg.norm(follower_pos - leader_pos)
            follower_errors.append({
                'simulation_time': row['simulation_time'],
                'x_follower': follower_pos[0],
                'y_follower': follower_pos[1],
                'z_follower': follower_pos[2],
                'x_leader': leader_pos[0],
                'y_leader': leader_pos[1],
                'z_leader': leader_pos[2],
                'error': error
            })
        df_follower_error = pd.DataFrame(follower_errors)
        df_follower_error.to_csv('follower_error_mobility.csv', index=False)

        # For Ardupilot
        follower_errors_ard = []
        for idx, row in self.merged_df_ardupilot.iterrows():
            follower_pos = np.array([row['x_follower'], row['y_follower'], row['z_follower']])
            leader_pos = np.array([row['x_leader'], row['y_leader'], row['z_leader']])
            error = np.linalg.norm(follower_pos - leader_pos)
            follower_errors_ard.append({
                'simulation_time': row['simulation_time'],
                'x_follower': follower_pos[0],
                'y_follower': follower_pos[1],
                'z_follower': follower_pos[2],
                'x_leader': leader_pos[0],
                'y_leader': leader_pos[1],
                'z_leader': leader_pos[2],
                'error': error
            })
        df_follower_error_ard = pd.DataFrame(follower_errors_ard)
        df_follower_error_ard.to_csv('follower_error_ardupilot.csv', index=False)
    
    def build_dataframes(self):
        if self.df_tracked_leader_ardupilot is None or \
              self.df_tracked_follower_ardupilot is None or \
              self.df_tracked_leader_mobility is None or \
              self.df_tracked_follower_mobility is None:
                print("Dataframes not initialized. Please read the CSV files first.")
                return
        
        self._build_tracked_dataframes()
        self._build_merged_dataframes()
        self._build_error_dataframes()

    def _build_merged_dataframes(self):
        # Analyze the extracted coordinates: missing values, distributions, etc.
        print(self.df_tracked_follower_mobility.describe())
        print(self.df_tracked_leader_mobility.describe())

        print(self.df_tracked_follower_mobility.info())
        print(self.df_tracked_leader_mobility.info())

        print(self.df_tracked_follower_ardupilot.describe())
        print(self.df_tracked_leader_ardupilot.describe())

        print(self.df_tracked_follower_ardupilot.info())
        print(self.df_tracked_leader_ardupilot.info())

        # Check for missing values in the newly created coordinate columns
        print("\nMissing values in coordinate columns for df_tracked_follower_mobility:")
        print(self.df_tracked_follower_mobility[['x_follower', 'y_follower', 'z_follower']].isnull().sum())

        print("\nMissing values in coordinate columns for df_tracked_leader_ardupilot:")
        print(self.df_tracked_leader_mobility[['x_leader', 'y_leader', 'z_leader']].isnull().sum())

        print("\nMissing values in coordinate columns for df_tracked_follower_ardupilot:")
        print(self.df_tracked_follower_ardupilot[['x_follower', 'y_follower', 'z_follower']].isnull().sum())

        print("\nMissing values in coordinate columns for df_tracked_leader_ardupilot:")
        print(self.df_tracked_leader_ardupilot[['x_leader', 'y_leader', 'z_leader']].isnull().sum())

        # Merge the tracked dataframes
        self.merged_df_mobility = pd.merge(
            self.df_tracked_follower_mobility,
            self.df_tracked_leader_mobility,
            on='simulation_time',
            how='inner'
        )
        self.merged_df_ardupilot = pd.merge(
            self.df_tracked_follower_ardupilot,
            self.df_tracked_leader_ardupilot,
            on='simulation_time',
            how='inner'
        )

        # Calculate the Euclidean distance
        self.merged_df_mobility['distance'] = np.sqrt(
            (self.merged_df_mobility['x_follower'] - self.merged_df_mobility['x_leader'])**2 +
            (self.merged_df_mobility['y_follower'] - self.merged_df_mobility['y_leader'])**2 +
            (self.merged_df_mobility['z_follower'] - self.merged_df_mobility['z_leader'])**2
        )
        self.merged_df_ardupilot['distance'] = np.sqrt(
            (self.merged_df_ardupilot['x_follower'] - self.merged_df_ardupilot['x_leader'])**2 +
            (self.merged_df_ardupilot['y_follower'] - self.merged_df_ardupilot['y_leader'])**2 +
            (self.merged_df_ardupilot['z_follower'] - self.merged_df_ardupilot['z_leader'])**2
        )

        # Remove rows with NaN values in the 'distance' column
        self.merged_df_mobility = self.merged_df_mobility.dropna(subset=['distance'])
        self.merged_df_ardupilot = self.merged_df_ardupilot.dropna(subset=['distance'])

        # Convert 'simulation_time' to numeric if it's not already
        if not pd.api.types.is_numeric_dtype(self.merged_df_mobility['simulation_time']):
            try:
                self.merged_df_mobility['simulation_time'] = pd.to_numeric(self.merged_df_mobility['simulation_time'])
            except ValueError:
                print("Warning: 'simulation_time' column could not be converted to numeric type.")

        if not pd.api.types.is_numeric_dtype(self.merged_df_ardupilot['simulation_time']):
            try:
                self.merged_df_ardupilot['simulation_time'] = pd.to_numeric(self.merged_df_ardupilot['simulation_time'])
            except ValueError:
                print("Warning: 'simulation_time' column could not be converted to numeric type.")

        print(self.merged_df_mobility.head(100))
        print(self.merged_df_mobility.info())

        print(self.merged_df_ardupilot.head(100))
        print(self.merged_df_ardupilot.info())

    def make_relative_distance_graph(self, output_file):
        # Create the plot
        plt.figure(figsize=(12, 7))  # Adjust figure size as needed
        plt.plot(self.merged_df_mobility['simulation_time'], self.merged_df_mobility['distance'], label="MobilityHandler")
        plt.plot(self.merged_df_ardupilot['simulation_time'], self.merged_df_ardupilot['distance'], label="ArdupilotMobilityHandler")

        # Mark the points on the graph where the leader reaches a new target position
        for df in [self.merged_df_mobility, self.merged_df_ardupilot]:
            current_point = 1
            for index, row in df.iterrows():
                target_time = row['simulation_time']
                if 'points' in row and row['points'] > current_point:
                    plt.text(target_time, row['distance'], f"Arrived at point: {target_time}s")
                    current_point = row['points']

        plt.xlabel("Simulation Time", fontsize=12)
        plt.ylabel("Distance (m)", fontsize=12)
        plt.title("Distance between Leader and Follower", fontsize=14)
        plt.grid(True)
        plt.xticks(fontsize=10)
        plt.yticks(fontsize=10)
        plt.legend() # Add legend to show the labels
        plt.tight_layout() # Adjust layout to prevent labels overlapping

        # Save the plot
        plt.savefig(output_file)

    def make_individual_distance_graph(self, output_file_follower, output_file_leader):
        print("Follower Mobility DataFrame Info:")
        self.df_tracked_follower_mobility.head()
        self.df_tracked_follower_mobility.describe()
        self.df_tracked_follower_mobility.info()
        print("Leader Mobility DataFrame Info:")
        self.df_tracked_leader_mobility.head()
        self.df_tracked_leader_mobility.describe()
        self.df_tracked_leader_mobility.info()
        print("Follower Ardupilot DataFrame Info:")
        self.df_tracked_follower_mobility.head()
        self.df_tracked_follower_mobility.describe()
        self.df_tracked_follower_mobility.info()
        print("Leader Ardupilot DataFrame Info:")
        self.df_tracked_leader_ardupilot.head()
        self.df_tracked_leader_ardupilot.describe()
        self.df_tracked_leader_ardupilot.info()
        # Distance to point (0, 0, 50)
        target = np.array([0, 0, 50])

        # Follower distances
        follower_mobility_dist = np.sqrt(
            (self.df_tracked_follower_mobility['x_follower'] - target[0])**2 +
            (self.df_tracked_follower_mobility['y_follower'] - target[1])**2 +
            (self.df_tracked_follower_mobility['z_follower'] - target[2])**2
        )
        follower_ardupilot_dist = np.sqrt(
            (self.df_tracked_follower_ardupilot['x_follower'] - target[0])**2 +
            (self.df_tracked_follower_ardupilot['y_follower'] - target[1])**2 +
            (self.df_tracked_follower_ardupilot['z_follower'] - target[2])**2
        )

        # Plot follower distances
        plt.figure(figsize=(12, 7))
        plt.plot(self.df_tracked_follower_mobility['simulation_time'], follower_mobility_dist, label="MobilityHandler Follower")
        plt.plot(self.df_tracked_follower_ardupilot['simulation_time'], follower_ardupilot_dist, label="ArdupilotMobilityHandler Follower")
        plt.xlabel("Simulation Time", fontsize=12)
        plt.ylabel("Distance to (0,0,50) (m)", fontsize=12)
        plt.title("Follower Distance to Point (0,0,50)", fontsize=14)
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.savefig(output_file_follower)
        plt.close()

        # Leader distances
        leader_mobility_dist = np.sqrt(
            (self.df_tracked_leader_mobility['x_leader'] - target[0])**2 +
            (self.df_tracked_leader_mobility['y_leader'] - target[1])**2 +
            (self.df_tracked_leader_mobility['z_leader'] - target[2])**2
        )
        leader_ardupilot_dist = np.sqrt(
            (self.df_tracked_leader_ardupilot['x_leader'] - target[0])**2 +
            (self.df_tracked_leader_ardupilot['y_leader'] - target[1])**2 +
            (self.df_tracked_leader_ardupilot['z_leader'] - target[2])**2
        )

        # Plot leader distances
        plt.figure(figsize=(12, 7))
        plt.plot(self.df_tracked_leader_mobility['simulation_time'], leader_mobility_dist, label="MobilityHandler Leader")
        plt.plot(self.df_tracked_leader_ardupilot['simulation_time'], leader_ardupilot_dist, label="ArdupilotMobilityHandler Leader")
        plt.xlabel("Simulation Time", fontsize=12)
        plt.ylabel("Distance to (0,0,50) (m)", fontsize=12)
        plt.title("Leader Distance to Point (0,0,50)", fontsize=14)
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.savefig(output_file_leader)
        plt.close()

if __name__ == "__main__":
    # Example usage
    graph_maker = GraphMaker()
    graph_maker.read_csv(
        sys.argv[1],  # Follower mobility CSV file
        sys.argv[2],  # Leader mobility CSV file 
        sys.argv[3],  # Follower ardupilot CSV file
        sys.argv[4]   # Leader ardupilot CSV file
    )
    graph_maker.build_dataframes()
    graph_maker.print_dataframes_info()
    graph_maker.make_relative_distance_graph(sys.argv[5])  # Output file for relative distance graph
    graph_maker.make_individual_distance_graph(sys.argv[6], sys.argv[7])  # Output files for individual distance graphs
    print("Graphs created successfully.")