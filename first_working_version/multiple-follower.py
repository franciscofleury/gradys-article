from experiments.get_follower.double_speed.leader import LeaderProtocol
from experiments.get_follower.double_speed.follower import FollowerProtocol
from test import Test

print("Running get_follower test with equal speed...")
test = Test(test_name="straight_2speed5_get2_duration210",duration=210, transmission_range=50000)

def multiple_follower(builder):
    builder.add_node(LeaderProtocol, (0, 0, 50))
    builder.add_node(FollowerProtocol, (10, 10, 50))
    builder.add_node(FollowerProtocol, (-10, 10, 50))
    builder.add_node(FollowerProtocol, (10, -10, 50))
    builder.add_node(FollowerProtocol, (-10, -10, 50))


test.write_test(multiple_follower)

test.run_simulation()

test.plot_results()