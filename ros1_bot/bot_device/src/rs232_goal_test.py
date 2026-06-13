#!/usr/bin/env python

import rospy
import actionlib
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from geometry_msgs.msg import Point, Quaternion
from std_msgs.msg import String
import tf
import time
import serial
from actionlib_msgs.msg import *
from rosgraph_msgs.msg import Log
from sensor_msgs.msg import BatteryState
from tf.transformations import quaternion_from_euler
from geometry_msgs.msg import PoseWithCovarianceStamped, Pose2D
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal, MoveBaseActionResult


## x, y, theta(rad)
POSE = {
    'goal_0': [-0.05560312692805627, 0.07435166422015935, -0.006591000100295913],
    'goal_1': [7.030464085446724, -10.650404169571999, -0.03152697043085247],
    'goal_2': [3.812982175716215, -57.94937009581695, 1.5769442533960472],
    'goal_3': [29.97292957310249, -24.86597837313146, -1.6168260333773452]
}

currentState_RDD = 0


class rs232Info:
    serialPort:     str = '/dev/RS232_MSB_Comm'
    serialBaudrate: int = 115200

class location:
    x:              float = 0.0
    y:              float = 0.0
    th:             float = 0.0

class state:
    none:           int = 0
    ready:          int = 1
    move:           int = 2
    load:           int = 3
    Unload:         int = 4
    initial:        int = 5
    error:          int = 9

class move:
    pending:        int = 0
    active:         int = 1
    moveCancel:     int = 2
    succeeded:      int = 3
    aborted:        int = 4
    rejected:       int = 5
    recalled:       int = 8
    lost:           int = 9 

class error:
    none:           int = 0
    ems:            int = 1
    cannotMove:     int = 2
    cannotLoad:     int = 3
    cannotUnload:   int = 4
    robot:          int = 9

def SendMsbMsg(rs232Comm):
    global currentState_RDD    

    sendMsg_rs232 = currentState_RDD.to_bytes(1, byteorder='big')
    
    rs232Comm.write(sendMsg_rs232)
    
    return


def RecvMsbMsg(rs232Comm):
    global currentState_RDD, currentError_RDD    

    recvMsg_rs232 = rs232Comm.read(2)
    
    currentState_RDD = int.from_bytes(recvMsg_rs232[0:1], byteorder='big')
    currentError_RDD = int.from_bytes(recvMsg_rs232[1:], byteorder='big')

    return

def ControlMSB(rs232Comm):
    SendMsbMsg(rs232Comm)
    time.sleep(0.1)
    RecvMsbMsg(rs232Comm)
    time.sleep(0.1)



class GoalTest():
    def __init__(self):
        rospy.Subscriber("rs232_goal_test", String, self.goal_test_cb)

    def goal_test_cb(self, msg):
        global currentState_RDD    
        currentState_RDD = state.none
        
        rs232Comm = serial.Serial(rs232Info.serialPort, rs232Info.serialBaudrate, timeout=None)

        if msg.data == "":
            print("start, none -> ready")
            currentState_RDD = state.ready 
            ControlMSB(rs232Comm)
            print("currentState_RDD: %d"%currentState_RDD)
            time.sleep(0.1)

            while True:
                print("ready -> initial")
                # currentState_RDD = state.initial
                print("currentState_RDD: %d"%currentState_RDD)
                time.sleep(5)

                print("initial -> load")
                currentState_RDD = state.load
                ControlMSB(rs232Comm)
                print("currentState_RDD: %d"%currentState_RDD)

                print('load -> move to point 1')
                currentState_RDD = state.move
                ControlMSB(rs232Comm)
                print("currentState_RDD: %d"%currentState_RDD)
                # result1 = self.movebase_client(POSE['goal_0'][0], POSE['goal_0'][1], POSE['goal_0'][2])
                result1 = self.movebase_client(POSE['goal_1'][0], POSE['goal_1'][1], POSE['goal_1'][2])
                if result1 is not None:
                    rospy.sleep(1)
                    currentState_RDD = state.ready
                    ControlMSB(rs232Comm)
                    print("currentState_RDD: %d"%currentState_RDD)


                    print("arrive point 1 -> unload")
                    currentState_RDD = state.Unload
                    SendMsbMsg(rs232Comm)
                    # ControlMSB(rs232Comm)
                    print("currentState_RDD: %d"%currentState_RDD)
                    rospy.sleep(10)

                    currentState_RDD = state.ready
                    ControlMSB(rs232Comm)


                    print("unload -> move to point 0")
                    currentState_RDD = state.move
                    ControlMSB(rs232Comm)
                    print("currentState_RDD: %d"%currentState_RDD)
                    result2 = self.movebase_client(POSE['goal_0'][0], POSE['goal_0'][1], POSE['goal_0'][2])
                    if result2 is not None:
                        rospy.sleep(1)

                        print("arrive point 0 -> ready")
                        currentState_RDD = state.ready
                        ControlMSB(rs232Comm)
                        print("currentState_RDD: %d"%currentState_RDD)

                        print("done")
                        break

    def movebase_client(self, goal_x, goal_y, goal_theta):
        client = actionlib.SimpleActionClient('move_base', MoveBaseAction)

        client.wait_for_server()

        goal = MoveBaseGoal()
        goal.target_pose.header.frame_id = "map"  # Set the reference frame
        goal.target_pose.header.stamp = rospy.Time.now()

        goal.target_pose.pose.position.x = goal_x
        goal.target_pose.pose.position.y = goal_y
        goal.target_pose.pose.position.z = 0.0

        quaternion = tf.transformations.quaternion_from_euler(0, 0, goal_theta)
        goal.target_pose.pose.orientation = Quaternion(*quaternion)

        client.send_goal(goal)

        wait = client.wait_for_result()

        if not wait:
            rospy.logerr("Action server not available!")
            rospy.signal_shutdown("Action server not available!")
        else:
            return client.get_result()

if __name__ == '__main__':
    try:
        rospy.init_node("rs232_goal_test")
        goal_test = GoalTest()
        rospy.spin()
    except rospy.ROSInterruptException:
        rospy.loginfo("Goal test node terminated.")
