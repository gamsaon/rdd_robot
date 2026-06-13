#!/usr/bin/env python3

import rospy, roslaunch, yaml, rospkg, traceback
import os, signal, subprocess, tf, tarfile, copy

from std_msgs.msg import String
from geometry_msgs.msg import Pose2D
from bot_msgs.msg import RobotState

from std_srvs.srv import Trigger
from bot_msgs.srv import SaveMap, SaveMapResponse, string_srv, GetStringList
from cartographer_ros_msgs.srv import WriteState

import dynamic_reconfigure.client
from dynamic_reconfigure.msg import Config


# H/W info & Path Defination
HOME_DIR = os.getenv("HOME")
ROS_DB_PATH = os.getenv("ROS_DB_PATH")
MAP_DIR = ROS_DB_PATH + "/map"
SUBMAP_DIR = MAP_DIR+"/map_list"


# Source location for botcore
ROS_PACK = rospkg.RosPack()
CORE_PATH = os.path.join(ROS_PACK.get_path("bot_bringup"),"core_launch/")
DEVICE_PATH = os.path.join(ROS_PACK.get_path("bot_parameters"), "robot_setting.yaml")

ROBOT_ON = CORE_PATH + "roboton.launch.xml"
NAVIGATION = CORE_PATH + "nav.launch.xml"
SLAM = CORE_PATH + "slam.launch.xml"

def check_path():
	if not os.path.exists(SUBMAP_DIR):
		os.makedirs(SUBMAP_DIR)

class BotCore():
	def __init__(self):
		self.listener = tf.TransformListener()

		# Parameters
		self.is_exit_thread = False
		self.mode = "NAV"
		self.last_mode = "NAV"
		self.robot_pose = RobotState()

		# Publisher
		self.pubs = {}
		self.pubs["MODE"] = rospy.Publisher("~MODE", String, queue_size=1)
		# self.pubs["TASK_MODE"] = rospy.Publisher("~TASK_MODE", String, queue_size=1)

		# Subscriber	
		self.subs = []
		self.subs.append(rospy.Subscriber("bot_mode", String, self.bot_mode))
		self.subs.append(rospy.Subscriber("robot_state", RobotState, self.robotstate_cb))

		# Service
		self.srvs = []
		self.srvs.append(rospy.Service("save_map", SaveMap, self.save_map))
		self.srvs.append(rospy.Service("set_origin_footprint", Trigger, self.set_origin_footprint_cb))
		self.srvs.append(rospy.Service("get_map_list", GetStringList, self.get_map_list_cb))
		self.srvs.append(rospy.Service("del_sub_map", string_srv, self.del_sub_map_cb))
		self.srvs.append(rospy.Service("save_sub_map", string_srv, self.save_sub_map_cb))


	def __del__(self):
		for pub in self.pubs.values(): pub.unregister()
		for sub in self.subs: sub.unregister()
		for srv in self.srvs: srv.unregister()
		rospy.loginfo("Bot Core is shutdowned")


	def set_model(self):
		with open(DEVICE_PATH) as f:
			spec = yaml.safe_load(f)

		param_list = ["footprint"]

		for arg, value in spec.items():
			if arg in param_list and value != '':
				if arg == "footprint":
					polygon = value.split(',')
					footprint = "[[%s,%s],[%s,%s],[%s,%s],[%s,%s]]"%(polygon[0],polygon[2],polygon[1],polygon[2],polygon[1],polygon[3],polygon[0],polygon[3])
					os.environ["footprint"] = footprint

				rospy.set_param(arg,value)
			else:
				os.environ[arg] = value
			rospy.logwarn("[botcore] Set Param [%s] = %s"%(arg,value))


	def bot_mode(self, msg):
		self.last_pose = self.robot_pose
		if msg.data in ["INIT", "NAV", "SLAM", "RESET"]:
			rospy.loginfo("Robot starts with %s mode"%msg.data)
			self.mode = msg.data
		else: rospy.logwarn("Robot has got wrong type of mode")


	def robotstate_cb(self, msg):
		self.robot_pose = msg.pose


	def call_savemap(self, filename, include_unfinished_submaps):
		""" save map for cartographer
		"""
		srv_name = "write_state"
		try:
			rospy.wait_for_service(srv_name, timeout=0.5)
			srvs = rospy.ServiceProxy(srv_name, WriteState)
			resp = srvs.call(filename, include_unfinished_submaps)
			return resp.status.code
		except rospy.ServiceException as e:
			rospy.logerr("[botcore]Service call failed(call_savemap): %s"%e); return -1
		except rospy.ROSException as e:
			rospy.logerr("[botcore]TimeOut(call_savemap):%s"%e); return -1


	def save_map(self, req):
		if self.mode == "SLAM":
			if not os.path.exists(MAP_DIR):
				os.mkdir(MAP_DIR)

			# Save PBstreams
			fname = "%s/map.pbstream"%MAP_DIR
			sm_status = self.call_savemap(fname, False)
			if not sm_status == 0:
				message = "[botcore]SaveMap call is Fault!:%d"%sm_status
				rospy.logerr(message);	return SaveMapResponse(False,message,'','')

			subprocess.Popen('rosrun map_server map_saver --occ 50 --free 40 -f %s/map'%(MAP_DIR), shell=True)

			if not req.save_in_db:
				message = "Save map call is succeeded (not in DB)"
				return SaveMapResponse(True,message,'','')
			else:
				message = "Save map call is succeeded (in DB)"
				return SaveMapResponse(True, message, '', '')


	def get_map_list_cb(self,req):
		success = True		
		map_list = os.listdir(SUBMAP_DIR)
		return success,map_list
		
	def del_sub_map_cb(self,req):
		success = True
		message = ""
		map_id = req.data
		if not os.path.exists(SUBMAP_DIR+"/%s"%map_id):
			success = False
			message = "%s is not exists"%map_id
		else:
			os.system("rm -rf %s/%s"%(SUBMAP_DIR,map_id))
			success = True
			message = "succes to delete %s map info"%map_id
		return success,message

	def save_sub_map_cb(self,req):
		success = True
		message = ""
		map_id = req.data
		path = SUBMAP_DIR+"/"+map_id
		neccessary_file = ["map.yaml", "map.pgm", "map.posegraph", "map.data"]
		for f in neccessary_file:
			if not os.path.isfile(MAP_DIR+"/"+f):
				success = False
				message = "%s is not exists"%f
				break
		if success:
			if not os.path.exists(path):
				os.mkdir(path)
			os.system("cp -rp %s/map.* %s"%(MAP_DIR,path))
			success = True
			message = "[%s] success to make submap"%map_id
		return success,message

	def set_origin_footprint_cb(self,req):		
		def calc_footprint_ratio(footprint):
			"""
				input footprint
				return footprint ratio (width/height)
			"""
			input_footprint = eval(str(footprint))
			width = abs(float(input_footprint[0][0])) + abs(float(input_footprint[2][0]))
			height = abs(float(input_footprint[0][1])) + abs(float(input_footprint[2][1]))
			return width/height
		def get_origin_footprint():
			"""
				return Polygon type
			"""
			bot_footprint = rospy.get_param("footprint").replace(" ","").split(",")
			movebase_footprint = "[[%s,%s],[%s,%s],[%s,%s],[%s,%s]]"%(
				bot_footprint[0],bot_footprint[2],
				bot_footprint[1],bot_footprint[2],
				bot_footprint[1],bot_footprint[3],
				bot_footprint[0],bot_footprint[3]
			)
			return movebase_footprint
		
		DEFAULT_SCALING_FACTOR = 5.0
		_value = get_origin_footprint()		
		_scale_factor = DEFAULT_SCALING_FACTOR
		srv_name = "move_base/local_costmap"
		data = {'footprint':_value}
		self._call_dynamic_reconfigure(srv_name,data)
		# srv_name_scale_factor = "move_base/local_costmap/local_inflation_layer"
		srv_name_scale_factor = "move_base/local_costmap/inflation_layer"
		data_scale_factor = {'cost_scaling_factor':_scale_factor}
		self._call_dynamic_reconfigure(srv_name_scale_factor,data_scale_factor)
		
	def _call_dynamic_reconfigure(self,srv_name, val_dict):
		def check_validation(val_dict,is_check=False):
			def is_find(list_find,key,value,it):
				is_find = False                
				for param in it:
					if key == param.name:
						is_find = True
						break
				list_find.append(is_find)                
			
			def make_log(key,value,_is_find):                
				if not _is_find:
					rospy.logwarn("[dynamic_reconfigure][%s] is not contains [%s]. it will be remove"%(srv_name,key))                
			
			_val_dict = copy.deepcopy(val_dict)
			success = True
			topic_name = srv_name+"/parameter_updates"
			dynamic_parameters = rospy.wait_for_message(topic_name,Config,timeout=1.0)		
			for key,value in zip(val_dict.keys(),val_dict.values()):			
				list_find = []
				is_find(list_find,key,value,dynamic_parameters.bools)
				is_find(list_find,key,value,dynamic_parameters.ints)
				is_find(list_find,key,value,dynamic_parameters.strs)
				is_find(list_find,key,value,dynamic_parameters.doubles)			
				_is_find = True if True in list_find else False                
				make_log(key,value,_is_find)
				if not _is_find:
					success = False                
				if not _is_find and key in _val_dict:
					del _val_dict[key] ### remove unmatched param name				
			val_dict = _val_dict
			return success, val_dict
		def check_parameters(val_dict,parameters):
			success = True
			for key,value in zip(val_dict.keys(),val_dict.values()):
				if key in parameters and value != parameters[key]:
					rospy.logwarn("[dynamic_reconfigure][%s][%s] fail to change parameter. desired value is %s."%(srv_name,key,value))
					success = False
			return success
		try:
			success, val_dict = check_validation(val_dict,is_check=True) ## validation check
			rospy.logwarn("[call_dynamic_reconfigure] set parameters = %s"%val_dict)
			client = dynamic_reconfigure.client.Client(srv_name,timeout=0.5)
			res = client.update_configuration(val_dict)
			success = check_parameters(val_dict,res) ## setting check
			if not success:
				rospy.logwarn("[call_dynamic_reconfigure] fail to set param [%s],%s"%(srv_name,val_dict))
			return True, "set dynamic_reconfigure: %s"%val_dict
		except Exception as e:
			rospy.logwarn("[%s]set dynamic_reconfigure \n%s\n%s"%(srv_name,val_dict,traceback.format_exc()))
			return False, "%s"%e



	######################################################
	# Main Routines ######################################
	######################################################
	def botcore_start(self):
		# Get uuid from ros configure
		uuid = roslaunch.rlutil.get_or_generate_uuid(None, False)
		roslaunch.configure_logging(uuid)

		# INIT Mode launch
		eco_launch = roslaunch.parent.ROSLaunchParent(uuid, [ROBOT_ON])
		eco_launch.start()

		# Signal handler for is_exit_thread
		signal.signal(signal.SIGINT, self.sigint_handler)

		# Main Routine Start
		self.mode = "NAV"
		self.last_mode = "NAV"

		while not rospy.is_shutdown():
			if self.is_exit_thread == True:
				break

			if self.mode == "INIT":
				rospy.loginfo("INIT-Mode is on")
				self.routine_spin()
				self.last_mode = "INIT"

			elif self.mode == "NAV":
				launch = roslaunch.parent.ROSLaunchParent(uuid, [NAVIGATION])
				launch.start()
				rospy.loginfo("NAV-Mode is on")
				rospy.sleep(1)
				rospy.loginfo("Service restart")
				self.routine_spin()
				launch.shutdown()
				rospy.sleep(0.5)
				self.last_mode = "NAV"

			elif self.mode == "SLAM":
				launch = roslaunch.parent.ROSLaunchParent(uuid, [SLAM])
				launch.start()
				rospy.loginfo("SLAM-Mode is On")
				self.routine_spin()
				launch.shutdown();rospy.sleep(0.5)
				self.last_mode = "SLAM"

			elif self.mode == "RESET":
				rospy.loginfo("Robot system is rebooted")
				eco_launch.shutdown()
				rospy.sleep(0.5)
				self.is_exit_thread = True

			else:
				rospy.logerr("Something is wrong. The Bot Core will be shutdowned soon.")
				break

		eco_launch.shutdown()
		rospy.sleep(0.5)
		rospy.logwarn("ROS service restart")
		os.system("sudo service bot restart")


	def routine_spin(self):
		now_mode = self.mode

		while now_mode == self.mode:
			rospy.sleep(1)
			self.pubs["MODE"].publish(self.mode)
			if self.is_exit_thread == True:
				break

	def sigint_handler(self, signum, frame):
		self.is_exit_thread = True


if __name__=="__main__":
	rospy.init_node('bot_core')
	check_path()
	botcore = BotCore()
	botcore.set_model()
	botcore.botcore_start()
	rospy.spin()
