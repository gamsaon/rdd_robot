#! /usr/bin/env python
import rospy
import tf
import psutil
import yaml
import os
import traceback

from geometry_msgs.msg import Pose2D, PoseWithCovarianceStamped, PoseStamped
from bot_msgs.msg import RobotState
from bot_msgs.srv import GetPose, GetRState, SetInt
from std_srvs.srv import Empty, SetBool
from std_msgs.msg import Int32, Int16, Int8, Float32MultiArray, Header, Bool, Int32MultiArray, Int32, String, Float32

# PATH_ROS_DB = os.getenv("ROS_DB_PATH")
PATH_ROS_DB = "/home/sokim/ROS_DB"
YAML_FILE_POSE = 'lastpose.ckpoint.yaml'

# WorkState
NOT_RUNNING = -1
IDLE = 0x00 
WORK = 0x01
DOCK = 0x02
PAUSE = 0x03
CANCEL = 0x04
ABORT = 0x05
STAND_BY = 0x07
DOCK_OUT = 0x08
MAPPING = 0x0a

# Mode
INIT = 0x00
NAV = 0x01
SLAM = 0x02
RESET = 0x03

### THRESHOLD
THRESHOLD_CPU_ALARM = 70 ## [%]

pre_log = {}
def log_constraint(msg,log_type=rospy.INFO):
    """
    For constraint iterative log.
    Just print log message only once for 5 second
    """
    global pre_log
    CONSTRAINT_TIME = 5.0
    if msg in pre_log:
        pre_log_t = pre_log[msg]
        if (rospy.Time.now() - pre_log_t).to_sec() < CONSTRAINT_TIME:
            return

    if log_type == rospy.INFO:
        rospy.loginfo(msg)
    elif log_type == rospy.WARN:
        rospy.logwarn(msg)
    elif log_type == rospy.ERROR:
        rospy.logerr(msg)
    elif log_type == rospy.FATAL:
        rospy.logfatal(msg)
    pre_log[msg] = rospy.Time.now()


class RobotStatePublisher():
	def shutdown(self):
		rospy.logerr("[RobotStatePublisher] ROS is shutdown!!")
		self.is_shutdown = True

	def __init__(self):
		# Parameters
		self.is_shutdown = False
		self.slam_init_pose_flag = False
		self.pose_initialized = False
		self.num_of_retries = 0	
		self.update_t = rospy.Time.now()
		self.cpu_percent = 0

		# WorkState Initialize
		self.old_workstate = IDLE
		self.workstate = IDLE

		# Initialize
		self.listener = tf.TransformListener()

		# Robot States
		self.rs_ = RobotState()
		self.rs_.workstate = self.workstate

		# Robot Mode
		self.mode = NAV
		self.last_mode = NAV

		# Publishers
		self.pubs = {}
		self.pubs["robot_state"] = rospy.Publisher('robot_state',RobotState, queue_size=3)
		self.pubs["robot_pose"] = rospy.Publisher('robot_pose', Pose2D, queue_size=3)
		self.pubs["initial_pose"] = rospy.Publisher('initial_pose', PoseWithCovarianceStamped, queue_size=1)

		# Subscribers
		self.subs = []
		self.subs.append(rospy.Subscriber('initialpose', PoseWithCovarianceStamped, self.initial_pose_cb))
		self.subs.append(rospy.Subscriber('bot_mode',String, self.mode_cb))

		# Service Servers
		rospy.Service('get_pose', GetPose, self.getpose_cb)
		rospy.Service('get_rstate', GetRState, self.getrstate_cb)
		rospy.Service('set_workstate', SetInt, self.set_workstate_cb)


	def set_workstate_cb(self, req):
		temp = req.data
		if not temp == self.workstate:
			self.old_workstate = self.workstate
			self.workstate = req.data
			rospy.logwarn("[robotstate_pub] Set workstate: %d -> %d"%(self.old_workstate, self.workstate))
		else:
			rospy.logwarn("[robotstate_pub] Set same workstate: %d"%self.workstate)

		if self.workstate == ABORT and not(self.old_workstate == ABORT):
			self.call_reposition_cov()
			rospy.logwarn("[RobotStatePub] Covariance Published for Reposition!!")

		return self.workstate


	def call_reposition_cov(self):
		try:
			rospy.wait_for_service('cov_reposition', timeout=0.5)
			srvs = rospy.ServiceProxy('cov_reposition', Empty)
			srvs.call()
		except rospy.ServiceException as e:
			rospy.logwarn("Service call for cov_reposition is failed")
		except rospy.ROSException as e:
			rospy.logwarn("Communication error is raised calling cov_reposition service. Recheck the connection")

	def initial_pose_cb(self, msg):
		try:
			pose = PoseWithCovarianceStamped()
			# pose.header.stamp = pose.header.stamp
			pose.header.stamp = rospy.Time.now()
			pose.header.frame_id = 'map'
			pose.pose.pose.position.x = msg.pose.pose.position.x
			pose.pose.pose.position.y = msg.pose.pose.position.y
			# pose.pose.pose.position.x = msg.x
			# pose.pose.pose.position.y = msg.y
			# pose.pose.pose.position.z = 0

			# quat = tf.transformations.quaternion_from_euler(0.0, 0.0, msg.theta)
			quat = tf.transformations.quaternion_from_euler(0.0, 0.0, msg.pose.pose.orientation.z)
			pose.pose.pose.orientation.z = quat[2]
			pose.pose.pose.orientation.w = quat[3]

			self.pubs["initial_pose"].publish(pose)
			rospy.loginfo("Robot pose has been initialized")
		except:
			rospy.logwarn("Robot pose initializing is failed. Try again (%s)"%traceback.format_exc())

	# def initial_pose_cb(self, msg):
	# 	try:	
	# 		pose = PoseStamped()
	# 		pose.header.frame_id = "map"
	# 		pose.header.stamp = msg.header.stamp
	# 		# pose.header.stamp = rospy.Time.now()
	# 		pose.pose.position.x = msg.pose.pose.position.x
	# 		pose.pose.position.y = msg.pose.pose.position.y
	# 		pose.pose.position.z = 0

	# 		quat = msg.pose.pose.orientation
	# 		quaternion = (quat.x, quat.y, quat.z, quat.w)
	# 		euler = tf.transformations.euler_from_quaternion(quaternion)
	# 		roll, pitch, yaw = euler

	# 		pose.pose.orientation.x = 0
	# 		pose.pose.orientation.y = 0
	# 		pose.pose.orientation.z = yaw
	# 		pose.pose.orientation.w = 0

	# 		self.pubs["initial_pose"].publish(pose)
	# 		rospy.loginfo("Robot pose has been initialized")
	# 	except:
	# 		rospy.logwarn("Robot pose initializing is failed. Try again")

	def mode_cb(self, msg):
		if msg.data == "INIT":
			self.mode = INIT
		elif msg.data == "NAV":
			self.mode = NAV
		elif msg.data == "SLAM":
			self.mode = SLAM
		elif msg.data == "RESET":
			self.mode = RESET

		if (self.last_mode == SLAM) and self.mode == NAV:
			self.slam_init_pose_flag = True
			self.workstate = IDLE

		if not self.mode == self.last_mode:
			self.last_mode = self.mode

	# check and create folder 
	def check_path(self):
		try:
			if not os.path.isdir(PATH_ROS_DB):
				os.mkdir(PATH_ROS_DB)
			if not os.path.isfile("%s/%s"%(PATH_ROS_DB,YAML_FILE_POSE)):
				fp = open("%s/%s"%(PATH_ROS_DB,YAML_FILE_POSE), mode='w')
				lastpose = {"trans":[0.0,0.0,0,0],"quat":[0.0,0.0,0.0,1.0]}
				yaml.dump(lastpose,fp)
				fp.close()
		except Exception as e:
			rospy.logwarn("Path checking to create the folder is failed")

	def getpose_cb(self,req):
		return GetPoseResponse(self.rs_.pose)

	def getrstate_cb(self,req):
		return GetRStateResponse(self.rs_)

	def update_start(self):
		ps_count = 0
		while not self.is_shutdown:
			try:
				self.rs_.pose = self.pose_update(self.listener)
				self.rs_.workstate = self.workstate
				self.pubs["robot_state"].publish(self.rs_)
				self.pubs["robot_pose"].publish(self.rs_.pose)

				if self.rs_.workstate == CANCEL:
					self.workstate = IDLE
				rospy.sleep(0.1)
			except Exception as e:
				rospy.logerr("Robot update is failed")
				rospy.sleep(1)

	def pose_update(self, listener):
		pose = Pose2D()
		try:
			(trans, quaternion) = self.listener.lookupTransform('map', 'base_footprint', rospy.Time(0))
			
			pose.x = trans[0]; pose.y = trans[1]
			pose.theta = tf.transformations.euler_from_quaternion(quaternion)[2]
			self.save_pose(trans,quaternion)

			if self.pose_initialized and not self.slam_init_pose_flag:
				self.save_pose(trans,quaternion)
			else:
				if self.check_amcl():
					self.pose_initialized = True
					self.slam_init_pose_flag = False
					rospy.sleep(1)
				elif self.num_of_retries > 3:
					self.pose_initialized = True; rospy.sleep(1)
				else:
					self.pose_initialized = False; rospy.sleep(3)
					self.num_of_retries = self.num_of_retries + 1
			if self.workstate == NOT_RUNNING:
				self.set_workstate_cb(SetInt()._request_class(IDLE))
		except (tf.LookupException, tf.ConnectivityException, tf.ExtrapolationException):
			pose = self.load_pose()
			if self.workstate != NOT_RUNNING:
				self.set_workstate_cb(SetInt()._request_class(NOT_RUNNING))
			if not self.pose_initialized:
				log_constraint("Robot could not initialize robot pose yet.",rospy.WARN)
			else:
				self.pose_initialized = False
				self.num_of_retries = 0
		return pose


	def save_pose(self, trans, quaternion):
		if (rospy.Time.now() - self.update_t).to_sec() < 1.0:
			return
		try:
			if not os.path.exists(PATH_ROS_DB): 
				os.mkdir(PATH_ROS_DB, 0o755)

			lastpose = {"trans": trans, "quat": quaternion}
			with open('%s/%s.temp' % (PATH_ROS_DB, YAML_FILE_POSE), mode='w') as f:
				yaml.dump(lastpose, f)
			os.rename('%s/%s.temp' % (PATH_ROS_DB, YAML_FILE_POSE), '%s/%s' % (PATH_ROS_DB, YAML_FILE_POSE))
			self.update_t = rospy.Time.now()
		except Exception as e:
			rospy.logwarn("To Save robot pose is failed: {}".format(e))


	def load_pose(self):
		pose = Pose2D()
		try:
			with open('%s/%s'%(PATH_ROS_DB,YAML_FILE_POSE), mode= 'r') as f:
				conf = yaml.load(f)
				pose.x = conf['trans'][0]
				pose.y = conf['trans'][1]
				pose.theta = conf['quat'][0]
				# rospy.logwarn("[RobotStatePub] Loading pose from yaml is successed!!")

		except Exception as e:
			rospy.logwarn("[RobotStatePub] Failed to load pose from yaml..")

		return pose


	def check_amcl(self):
		wait_timeout = 10.0
		t1 = rospy.Time.now()

		try:
			while not self.is_shutdown and self.mode == NAV:
				nodes = os.popen("rosnode list | grep amcl").readlines()
				topics = os.popen("rostopic list | grep amcl_pose").readlines()
				rospy.sleep(0.5)
				if (rospy.Time.now() - t1).to_sec() > wait_timeout:
					rospy.logwarn("AMCL is not ready for 10 sec. AMCL will be refreshed")
					res = self.amcl_refresh()
					if res:
						rospy.loginfo("AMCL refresh is done ")
						t1 = rospy.Time.now()
						wait_timeout = 5.0
						continue
					else:
						rospy.logwarn("AMCL refresh is failed. Please check the amcl node")
						return False
				if not len(nodes) == 0 and not len(topics) == 0:
					rospy.loginfo("AMCL is working")
					rospy.sleep(1)
					break
			return True

		except Exception as e:
			rospy.logwarn("To load last pose is failed (%s)"%str(e))
			return False		

	def amcl_refresh(self):
		res = False
		try:
			rospy.loginfo("AMCL is not responding. AMCL refresh starts")
			os.system("kill -9 `rosnode info /amcl|grep Pid | cut -d' ' -f2`")
			
			rospy.sleep(1)
			timeout = 5.0
			t1 = rospy.Time.now()
			while not self.is_shutdown:
				try:
					if (rospy.Time.now() - t1).to_sec() > timeout:
						rospy.logwarn("AMCL refresh is failed")
						break
					nodes = os.popen("rosnode list | grep amcl").readlines()
					topics = os.popen("rostopic list | grep amcl_pose").readlines()
					rospy.logdebug("%s, %s"%(nodes,topics))
					if not len(nodes) == 0 and not len(topics) == 0:
						rospy.loginfo("AMCL is waked up")
						m_status_t = rospy.Time.now()
						res = True
						break
					rospy.sleep(0.5)
				except Exception as e:
					rospy.logwarn("Robot is failed to kill AMCL")
			return res
		except Exception as e:
			rospy.logwarn("Robot is failed to kill AMCL")
			return res


if __name__ == '__main__':
	rospy.init_node("robotstate_pub", anonymous=False)
	robot_state_publisher = RobotStatePublisher()
	rospy.on_shutdown(robot_state_publisher.shutdown)
	robot_state_publisher.check_path()
	robot_state_publisher.update_start()