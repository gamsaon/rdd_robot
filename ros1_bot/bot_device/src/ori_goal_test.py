#!/usr/bin/env python

import rospy
import actionlib
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from geometry_msgs.msg import Point, Quaternion
from std_msgs.msg import String
import tf

## x, y, theta
POSE = {'goal_0':[-0.05560312692805627, 0.07435166422015935, -0.006591000100295913],
        'goal_1':[7.030464085446724, -10.650404169571999, -0.03152697043085247], 
        'goal_2':[3.812982175716215, -57.94937009581695,   1.5769442533960472], 
        'goal_3':[29.97292957310249, -24.86597837313146,  -1.6168260333773452]
        }

class GoalTest():
    def __init__(self):
        rospy.Subscriber("goal_test", String, self.goal_test_cb)

    def goal_test_cb(self, msg): 
        goal_name = msg.data
        if goal_name in POSE:
            goal = POSE[goal_name]
            rospy.loginfo(f"Received goal: {goal_name}, sending to move_base: {goal}")
            result = self.movebase_client(goal[0], goal[1], goal[2])
            if result:
                rospy.loginfo("Goal execution done!")
        else:
            rospy.logwarn(f"Received unknown goal: {goal_name}")

    def movebase_client(self, goal_x, goal_y, goal_theta):
        # Create an action client
        client = actionlib.SimpleActionClient('move_base', MoveBaseAction)

        # Wait until the action server has started up and started listening for goals
        client.wait_for_server()

        # Create a new goal
        goal = MoveBaseGoal()
        goal.target_pose.header.frame_id = "map"  # Set the reference frame
        goal.target_pose.header.stamp = rospy.Time.now()

        # Set the goal position
        goal.target_pose.pose.position.x = goal_x
        goal.target_pose.pose.position.y = goal_y
        goal.target_pose.pose.position.z = 0.0

        # Set the goal orientation
        quaternion = tf.transformations.quaternion_from_euler(0, 0, goal_theta)
        goal.target_pose.pose.orientation = Quaternion(*quaternion)

        # Send the goal to the action server
        client.send_goal(goal)

        # Wait for the result
        wait = client.wait_for_result()

        # Check the result
        if not wait:
            rospy.logerr("Action server not available!")
            rospy.signal_shutdown("Action server not available!")
        else:
            return client.get_result()


if __name__ == '__main__':
    try:
        rospy.init_node("goal_test")
        goal_test = GoalTest()
        rospy.spin()
    except Exception as e:
        rospy.logwarn("[Goal Test] %s"%e)
