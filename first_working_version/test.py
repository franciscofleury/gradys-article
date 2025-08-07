import os

from gradysim.simulator.handler.communication import CommunicationHandler, CommunicationMedium
from gradysim.simulator.handler.mobility import MobilityHandler
from gradysim.simulator.handler.ardupilot_mobility import ArdupilotMobilityHandler
from gradysim.simulator.handler.timer import TimerHandler
from gradysim.simulator.simulation import SimulationBuilder, SimulationConfiguration, PositionScheme
from graph_maker import GraphMaker

class Test:
    def __init__(self, test_name, duration, transmission_range):
        self.test_name = test_name
        self.duration = duration
        self.transmission_range = transmission_range
        self.output_files = {}
        self.graph_maker = GraphMaker()

    def write_test(self, test):
        self.test = test

    def plot_results(self):
        # Define input and output files"
        mobility_follower, mobility_leader = self.output_files['mobility']
        ardupilot_follower, ardupilot_leader = self.output_files['ardupilot']
        output_file = f"images/distance_{self.test_name}.png"
        follower_output = f"images/distance_{self.test_name}_follower.png"
        leader_output = f"images/distance_{self.test_name}_leader.png"
        # Call make_graph
        self.graph_maker.read_csv(mobility_follower, mobility_leader, ardupilot_follower, ardupilot_leader)
        self.graph_maker.build_dataframes()
        self.graph_maker.make_relative_distance_graph(output_file)
        self.graph_maker.make_individual_distance_graph(follower_output, leader_output)

    def run_simulation(self):

        handlers = {
            "mobility": MobilityHandler, 
            "ardupilot": ArdupilotMobilityHandler
        }
        for handler_name, handler in handlers.items():
            self.builder = SimulationBuilder(SimulationConfiguration(duration=self.duration, debug=True, real_time= (handler_name == "ardupilot")))
            self.builder.add_handler(CommunicationHandler(CommunicationMedium(transmission_range=self.transmission_range)))
            self.builder.add_handler(TimerHandler())
            self.builder.add_handler(handler())
            #builder.add_handler(VisualizationHandler())

            self.test(self.builder)

            simulation = self.builder.build()
            simulation.start_simulation()

            # Move and rename CSV files to data directory
            follower_file = f'data/tracked_variables_{handler_name}_{self.test_name}_FollowerProtocol_1.csv'
            leader_file = f"data/tracked_variables_{handler_name}_{self.test_name}_LeaderProtocol_0.csv"
            os.system(f'mv tracked_variables__FollowerProtocol_1.csv {follower_file}')
            os.system(f'mv tracked_variables__LeaderProtocol_0.csv {leader_file}')
            self.output_files[handler_name] = (follower_file, leader_file)
    