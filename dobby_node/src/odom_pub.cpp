#include <memory>
#include "rclcpp/rclcpp.hpp"
#include <eigen3/Eigen/Dense>
#include "std_msgs/msg/int64_multi_array.hpp"
#include "nav_msgs/msg/odometry.hpp"
#include "geometry_msgs/msg/twist.hpp"
#include <iostream>
#include <chrono>
#include <cmath>
#include <geometry_msgs/msg/transform_stamped.hpp>
#include <tf2_ros/transform_broadcaster.h>
#include <tf2/LinearMath/Quaternion.h>
#define PI 3.14159265359

using std::placeholders::_1;
using namespace std::chrono_literals;


double xpos = 0.0;
double ypos = 0.0;
double theta = 0.0;

Eigen::Vector2d WheelSpeed;
Eigen::Vector3d ChassisDelta;
Eigen::MatrixXd H(3,2);

double current_time = 0.0;
double before_time = 0.0;
double dt = 0.01;
// double delta_pi_l = 0.0;
// double delta_pi_r = 0.0;
//double q[4] = {0.0};

double V_x = 0.0;
double V_y = 0.0;
double W = 0.0;

void quaternion_from_euler(double roll, double pitch, double yaw, double q[]);


class Odom : public rclcpp::Node
{
  public:
    Odom() : Node("odometry_node")
    {
      rpm_sub = this->create_subscription<std_msgs::msg::Int64MultiArray>(
      "/rpm", 10, std::bind(&Odom::odometry_cal, this, _1));

      publisher = this->create_publisher<nav_msgs::msg::Odometry>("/odom", 10);

      cmd_vel_sub = this->create_subscription<geometry_msgs::msg::Twist>(
      "cmd_vel", 10, std::bind(&Odom::cmd_vel_callback, this, _1));
      tfb_ = std::make_shared<tf2_ros::TransformBroadcaster>(this);
    }

  private:
  	
    void odometry_cal(const std_msgs::msg::Int64MultiArray::SharedPtr msg) const
    {
      rclcpp::Rate loop_rate(20);
      current_time = this->now().seconds();
      
      if (current_time != 0.0) 
      {
    	
      dt = current_time - before_time;
      
      nav_msgs::msg::Odometry odom_msg; 
      
      double rpm_r = msg->data[0];
      double rpm_l = msg->data[1];

      double omega_l = (rpm_l * (2 * PI) / 60);
      double omega_r = (rpm_r * (2 * PI) / 60);

      double distance_l = (omega_r - omega_l) * r * dt;
      double distance_c = (omega_r + omega_l) * r * dt / 2;

      xpos += distance_c * cos(theta);
      ypos += distance_c * sin(theta);
      theta += distance_l / wheel_base_length;


      // WheelSpeed << omega_l, omega_r;
      
      // H << -r/(2*b)        ,     r/(2*b),
      // 	   r*cos(theta)/2  ,  r*cos(theta)/2,
      // 	   r*sin(theta)/2  ,  r*sin(theta)/2;

      // ChassisDelta = H*WheelSpeed;

      // xpos = xpos + ChassisDelta(1) * dt;
      // ypos = ypos + ChassisDelta(2) * dt;
      // theta = theta + ChassisDelta(0) * dt;
     
      // std::cout << "odom" <<std::endl << "xpos = " << xpos << " , " << "ypos = " << ypos << " , " << "theta = " << theta << std::endl ;
      // std::cout << "omega_l = " << omega_l << std::endl << "omega_r = " << omega_r <<  std::endl; 
      //quaternion_from_euler(0,0,theta,q);
      tf2::Quaternion q;
      q.setRPY(0.0, 0.0, theta);
      
      odom_msg.header.stamp = this->now();
      odom_msg.header.frame_id = "odom";
      odom_msg.child_frame_id = "base_footprint";
      odom_msg.pose.pose.position.x = xpos ;
      odom_msg.pose.pose.position.y = ypos;
      odom_msg.pose.pose.position.z = 0;
      odom_msg.pose.pose.orientation.x = q.x();
      odom_msg.pose.pose.orientation.y = q.y();
      odom_msg.pose.pose.orientation.z = q.z();
      odom_msg.pose.pose.orientation.w = q.w();
      odom_msg.twist.twist.linear.x = V_x;
      odom_msg.twist.twist.linear.y = V_y;
      odom_msg.twist.twist.linear.z = 0;
      odom_msg.twist.twist.angular.x = 0;
      odom_msg.twist.twist.angular.y = 0;
      odom_msg.twist.twist.angular.z = W;

      geometry_msgs::msg::TransformStamped odom_tf;

      odom_tf.transform.translation.x = odom_msg.pose.pose.position.x-0.0859728751611104;
      odom_tf.transform.translation.y = odom_msg.pose.pose.position.y;
      odom_tf.transform.translation.z = odom_msg.pose.pose.position.z;
      odom_tf.transform.rotation = odom_msg.pose.pose.orientation;

      odom_tf.header.frame_id = "odom";
      odom_tf.child_frame_id = "base_footprint";
      odom_tf.header.stamp = odom_msg.header.stamp;

      publisher->publish(odom_msg);
      tfb_->sendTransform(odom_tf);
      }
      before_time = current_time;
      loop_rate.sleep();
    }

  void cmd_vel_callback(const geometry_msgs::msg::Twist::SharedPtr msg) const
    {
      V_x = msg->linear.x;
      V_y = msg->linear.y;
      W = msg->angular.z;


    }

    rclcpp::Subscription<std_msgs::msg::Int64MultiArray>::SharedPtr rpm_sub;
    rclcpp::Publisher<nav_msgs::msg::Odometry>::SharedPtr publisher;
    rclcpp::Subscription<geometry_msgs::msg::Twist>::SharedPtr cmd_vel_sub;
    std::shared_ptr<tf2_ros::TransformBroadcaster> tfb_;
    double r = 0.042; //Wheel radius 0.084
    double b = 0.09255; //From robot center to wheel distance  0.1851
    double wheel_base_length = 0.1851;
};


int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<Odom>());
  rclcpp::shutdown();
  return 0;
}
