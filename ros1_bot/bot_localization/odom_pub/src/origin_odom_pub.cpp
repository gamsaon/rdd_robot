/*********************************************************************
*
* Software License Agreement (BSD License)
*
*  Copyright (c) 2009, Willow Garage, Inc.
*  All rights reserved.
*
*  Redistribution and use in source and binary forms, with or without
*  modification, are permitted provided that the following conditions
*  are met:
*
*   * Redistributions of source code must retain the above copyright
*     notice, this list of conditions and the following disclaimer.
*   * Redistributions in binary form must reproduce the above
*     copyright notice, this list of conditions and the following
*     disclaimer in the documentation and/or other materials provided
*     with the distribution.
*   * Neither the name of Willow Garage, Inc. nor the names of its
*     contributors may be used to endorse or promote products derived
*     from this software without specific prior written permission.
*
*  THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
*  "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
*  LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS
*  FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE
*  COPYRIGHT OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT,
*  INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING,
*  BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
*  LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
*  CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
*  LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN
*  ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
*  POSSIBILITY OF SUCH DAMAGE.
*
* Author: Eitan Marder-Eppstein
*********************************************************************/
#include <ros/ros.h>
#include <tf/transform_broadcaster.h>
#include <nav_msgs/Odometry.h>
#include <geometry_msgs/Twist.h>
#include <std_msgs/Int32.h>
#include <string.h>
#include <geometry_msgs/Pose2D.h>


class Odometry{
	public:
		Odometry();
	private:
		ros::NodeHandle nh_;
		ros::NodeHandle private_nh_;

		ros::Publisher odom_pub_;
		ros::Subscriber feedvel_sub_;
		// ros::Subscriber emergency_sub_;
		ros::Subscriber pose_sub_;

		ros::Timer odom_publisher_;

		bool emergency_pushed_;

		double dx_ = 0.0;
		double dy_ = 0.0;
		double dr_ = 0.0;

		double vx_ = 0.0;
		double vy_ = 0.0;
		double vth_ = 0.0;

		double position_x_ = 0.0;
		double position_y_ = 0.0;
		double position_th_ = 0.0;

		double pose_x = 0.0;
		double pose_y = 0.0;
		double pose_th = 0.0;

		ros::Time current_time_, last_time_;

		std::string str_odom_, str_footprint_;

		void feedvelCallback(const geometry_msgs::Twist feed_vel);
		void robotposeCallback(const geometry_msgs::Pose2D robot_pose);
		void calculateOdom();
		void publishOdom();
		void odomPublisher(const ros::TimerEvent &e);
};

Odometry::Odometry():private_nh_("~")
{
	odom_pub_ = nh_.advertise<nav_msgs::Odometry>("odom", 50);

	feedvel_sub_ = nh_.subscribe("feed_vel", 20, &Odometry::feedvelCallback, this);
	odom_publisher_ = nh_.createTimer(ros::Duration(1/50.0), &Odometry::odomPublisher, this);
	// pose_sub_ = nh_.subscribe("robot_pose", 10, &Odometry::robotposeCallback, this );

	current_time_ = ros::Time::now();
	last_time_ = ros::Time::now();

	str_odom_ = "odom";
	str_footprint_ = "base_footprint";

}

void Odometry::feedvelCallback(const geometry_msgs::Twist feed_vel)
{
	// if(!emergency_pushed_){
	dx_ = feed_vel.linear.x;
	dy_ = 0;
	dr_ = feed_vel.angular.z;
	// }
	// else{
	// 	dx_ = 0;
	// 	dy_ = 0;
	// 	dr_ = 0;
	// }
}

// void Odometry::robotposeCallback(const geometry_msgs::Pose2D robot_pose)
// {
// 	pose_x = robot_pose.x;
// 	pose_y = robot_pose.y;
// 	pose_th = robot_pose.theta;

// }

void Odometry::calculateOdom()
{
	current_time_ = ros::Time::now();

	double dt, delta_x, delta_y, delta_th;

	vx_ = dx_;
	vy_ = dy_;
	vth_ = dr_;

	dt = (current_time_ - last_time_).toSec();
	delta_x = (vx_ * cos(position_th_) - vy_ * sin(position_th_)) * dt;
	delta_y = (vx_ * sin(position_th_) + vy_ * cos(position_th_)) * dt;
	delta_th = vth_ * dt;

	position_x_ += delta_x;
	position_y_ += delta_y;
	position_th_ += delta_th;

	last_time_ = current_time_;
}

void Odometry::publishOdom()
{
	// geometry_msgs::Quaternion odom_quat = tf::createQuaternionMsgFromYaw(position_th_);
	geometry_msgs::Quaternion odom_quat = tf::createQuaternionMsgFromYaw(pose_th);

	nav_msgs::Odometry odom;
	odom.header.stamp = current_time_;
	odom.header.frame_id = str_odom_;
	odom.child_frame_id = str_footprint_;

	// odom.pose.pose.position.x = pose_x;
	// odom.pose.pose.position.y = pose_y;
	odom.pose.pose.position.x = position_x_;
	odom.pose.pose.position.y = position_y_;
	odom.pose.pose.position.z = 0.0;
	odom.pose.pose.orientation = odom_quat;

	odom.twist.twist.linear.x = vx_;
	odom.twist.twist.linear.y = vy_;
	odom.twist.twist.angular.z = vth_;

	int x_covariance = 20;
	int y_covariance = 20;
	int yaw_covariance = 50;

	odom.pose.covariance[0] = x_covariance;
	odom.pose.covariance[7] = y_covariance;
	odom.pose.covariance[14] = FLT_MAX;
	odom.pose.covariance[21] = FLT_MAX;
	odom.pose.covariance[28] = FLT_MAX;
	odom.pose.covariance[35] = yaw_covariance;

	odom.twist.covariance[0] = .1;
	odom.twist.covariance[7] = .1;
	odom.twist.covariance[14] = 1000000000;
	odom.twist.covariance[21] = 1000000000;
	odom.twist.covariance[28] = 1000000000;
	odom.twist.covariance[35] = .1;

	odom_pub_.publish(odom);
}

void Odometry::odomPublisher(const ros::TimerEvent &e)
{
	calculateOdom();
	publishOdom();
}

int main(int argc, char** argv){
	ros::init(argc, argv, "odometry_publisher");

	Odometry odometry;
	ros::spin();
	return 0;
}
