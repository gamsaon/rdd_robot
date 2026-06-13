#!/usr/bin/env python3

import re
import os
import math
import time
import rospy
import psutil
import serial
import socket
import rosgraph
import threading
import actionlib
from actionlib_msgs.msg import *
from rosgraph_msgs.msg import Log
from sensor_msgs.msg import BatteryState
from tf.transformations import quaternion_from_euler
from geometry_msgs.msg import PoseWithCovarianceStamped, Pose2D
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal, MoveBaseActionResult

class tcpInfo:
    serverIP:       str  = '192.168.10.40'
    # serverIP:       str  = '127.0.0.1'
    tcpPort:        int  = 40000
    robotName:      str = 'RDD'
    sendIntervel:   int = 500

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

def SetRosInfo():
    rospy.Subscriber('/move_base/result', MoveBaseActionResult, CheckState_MoveEnd)
    rospy.Subscriber('/robot_pose', Pose2D, GetRobotPose)

    print("ROS Setting Finish")

    return actionlib.SimpleActionClient('move_base', MoveBaseAction)


def SetInitPose(x, y, theta):
    pub = rospy.Publisher('/initialpose', PoseWithCovarianceStamped, queue_size=10)
    rospy.sleep(0.5)

    init = PoseWithCovarianceStamped()
    init.header.seq = 0
    init.header.stamp = rospy.Time.now()
    init.header.frame_id = 'map'

    init.pose.pose.position.x = x
    init.pose.pose.position.y = y
    init.pose.pose.position.z = 0.0
    
    q = quaternion_from_euler(0, 0, math.radians(theta))

    init.pose.pose.orientation.x = q[0]
    init.pose.pose.orientation.y = q[1]
    init.pose.pose.orientation.z = q[2]
    init.pose.pose.orientation.w = q[3]

    pub.publish(init)
    rospy.loginfo("[INFO] Init Position: x={}, y={}, theta={}".format(x, y, theta))


def SetMovePose(x, y, theta):
    global clientAction    

    goal = MoveBaseGoal()
    goal.target_pose.header.seq = 0
    goal.target_pose.header.stamp = rospy.Time.now()
    goal.target_pose.header.frame_id = 'map'
    goal.target_pose.pose.position.x = x
    goal.target_pose.pose.position.y = y
    goal.target_pose.pose.position.z = 0.0

    q = quaternion_from_euler(0, 0, math.radians(theta))

    goal.target_pose.pose.orientation.x = q[0]
    goal.target_pose.pose.orientation.y = q[1]
    goal.target_pose.pose.orientation.z = q[2]
    goal.target_pose.pose.orientation.w = q[3]

    clientAction.send_goal(goal)
    rospy.loginfo("[INFO] Move Position: x={}, y={}, theta={}".format(x, y, theta))


def SetMoveStop():
    global clientAction

    clientAction.cancel_goal()
    rospy.loginfo("[INFO] move moveStop")


def CheckState_MoveEnd(data):
    global currentState_RDD, currentError_RDD

    if data.status.status == move.succeeded:
        time.sleep(0.5)
        
        currentState_RDD = state.ready
        
        rospy.loginfo("[INFO] move Complete")
    elif data.status.status == move.aborted or data.status.status == move.lost:
        currentState_RDD = state.error
        currentError_RDD = error.robot
        rospy.loginfo("[ERROR] Move Fail")

def GetRobotPose(msg):
    global robotPose
    
    robotPose.x = msg.x
    robotPose.y = msg.y
    robotPose.th = math.degrees(msg.theta)


def SendTcpMsg(tcpClient):
    global currentState_RDD, currentError_RDD, robotPose, isClientConnect

    while isClientConnect:
        startTime_sendTCP = time.time() * 1000        

        sendMsg_robotState = '_' + str(currentState_RDD) + '_'
        sendMsg_errorState = str(currentError_RDD) + '_'
        sendMsg_positionX = f"{(robotPose.x * 1000.0):.2f}" + '_'
        sendMsg_positionY = f"{(robotPose.y * 1000.0):.2f}" + '_'
        sendMsg_positionTH = f"{robotPose.th:.2f}" + '_'

        sendMsg_tcpClient = tcpInfo.robotName + sendMsg_robotState + sendMsg_errorState + sendMsg_positionX + sendMsg_positionY + sendMsg_positionTH

        try:
            tcpClient.sendall(sendMsg_tcpClient.encode())
        except:
            isClientConnect = False
            return

        endTime_sendTCP = time.time() * 1000
        
        timeInterval_sendTCP = int(endTime_sendTCP - startTime_sendTCP)

        if timeInterval_sendTCP < tcpInfo.sendIntervel:     time.sleep((tcpInfo.sendIntervel - timeInterval_sendTCP) / 1000.0) #500ms 주기로 전송
        

def RecvTcpMsg(tcpClient):
    global isClientConnect, currentDuty_RDD, currentError_RDD, targetPoint
    
    try:
        recvMsg_tcpClient = tcpClient.recv(1024).decode()
        parseMsg_tcpClient = recvMsg_tcpClient.split('_')
        recvMsg_robotName = parseMsg_tcpClient[0]

        if recvMsg_robotName == tcpInfo.robotName:
            lock.acquire()
            
            currentDuty_RDD = int(parseMsg_tcpClient[1])
            if (currentDuty_RDD == state.move or currentDuty_RDD == state.initial) and currentError_RDD == error.none:
                targetPoint.x = float(parseMsg_tcpClient[1]) 
                targetPoint.y = float(parseMsg_tcpClient[2])
                targetPoint.th = float(parseMsg_tcpClient[3])
                
            lock.release()
        
    except:
        isClientConnect = False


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


if __name__ == '__main__':
    currentState_RDD = state.none
    currentDuty_RDD = state.none
    currentError_RDD = error.none
    
    robotPose = location()
    targetPoint = location()
    
    isClientConnect = False

    lock = threading.Lock()

    rospy.init_node('RDD')
    clientAction = SetRosInfo()
    
    rs232Comm = serial.Serial(rs232Info.serialPort, rs232Info.serialBaudrate, timeout=None)

    tcpServer = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    tcpServer.bind((tcpInfo.serverIP, tcpInfo.tcpPort))
    tcpServer.listen()

    while(True):
        if not isClientConnect:
            try:
                print("try")
                tcpClient, clientAddr = tcpServer.accept()
                isClientConnect = True
            except:
                print("fail")
                time.sleep(0.2)
                continue
            
        else:
            print("connect")

            currentState_RDD = state.ready
            currentDuty_RDD = state.none
            
            ControlMSB(rs232Comm)

            th_send = threading.Thread(target=SendTcpMsg, args=(tcpClient,) ,daemon=True)
            th_send.start()
            time.sleep(1.0)

            while True:
                RecvTcpMsg(tcpClient)
                
                if not isClientConnect:
                    if currentState_RDD == state.move:  SetMoveStop()
                    if th_send.is_alive():  th_send.join()
                    tcpClient.close()
                    time.sleep(0.2)
                    currentState_RDD = state.none
                    ControlMSB(rs232Comm)
                    break
                
                elif currentState_RDD != currentDuty_RDD:
                    if currentState_RDD == state.none:
                        if currentDuty_RDD == state.ready:
                            currentState_RDD = state.ready
                            ControlMSB(rs232Comm)

                    elif currentState_RDD == state.ready:
                        if currentDuty_RDD == state.initial:
                            # SetInitPose(targetPoint.x, targetPoint.y, targetPoint.th)
                            SetInitPose(targetPoint.y, targetPoint.th, targetPoint.x)
                            ControlMSB(rs232Comm)
                            time.sleep(0.2)

                        elif currentDuty_RDD == state.move:
                            currentState_RDD = state.move
                            ControlMSB(rs232Comm)
                            
                            if(currentState_RDD != state.error):
                            #    SetMovePose(targetPoint.x, targetPoint.y, targetPoint.th)
                               SetMovePose(targetPoint.y, targetPoint.th, targetPoint.x)

                           
                        elif currentDuty_RDD == state.load:
                            currentState_RDD = state.load
                            ControlMSB(rs232Comm)
                            
                        elif currentDuty_RDD == state.Unload:
                            currentState_RDD = state.Unload
                            ControlMSB(rs232Comm)
                        
                        else:
                            continue
                        
                    elif currentState_RDD == state.error:
                        if currentDuty_RDD == state.none:
                            currentState_RDD = state.none
                            ControlMSB(rs232Comm)
                            
                        elif currentDuty_RDD == state.ready:
                            currentState_RDD = state.ready
                            ControlMSB(rs232Comm)                   
                
                currentDuty_RDD = currentState_RDD
                time.sleep(0.1)