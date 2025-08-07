from experiments.get_follower.double_speed.leader import LeaderProtocol
from experiments.get_follower.double_speed.follower import FollowerProtocol
from test import Test

print("Running get_follower test with equal speed...")
test = Test(test_name="straight_2speed5_get2_duration210",duration=210, transmission_range=50000)

def get_follower_test(builder):
    builder.add_node(LeaderProtocol, (0, 0, 50))
    builder.add_node(FollowerProtocol, (0, 0, 50))

test.write_test(get_follower_test)

test.run_simulation()

test.plot_results()