#include <ros/ros.h>
#include <tf/transform_broadcaster.h>
#include <tf2_ros/transform_broadcaster.h>
#include <nav_msgs/Odometry.h>
#include <geometry_msgs/Twist.h>
#include <std_msgs/Int32.h>
#include <std_msgs/Int16MultiArray.h>
#include <geometry_msgs/Pose2D.h>
#include <cmath>
#include <limits>
#include <string>

#define PI 3.14159265359

class Odometry {
public:
    Odometry();
private:
    ros::NodeHandle nh_;
    ros::NodeHandle private_nh_;

    ros::Subscriber rpm_sub_;
    ros::Publisher publisher_;
    ros::Subscriber cmd_vel_sub_;
    std::shared_ptr<tf2_ros::TransformBroadcaster> tfb_;
    bool publish_tf_;

    double r;
    double b;
    double wheel_base_length;

    double xpos;
    double ypos;
    double theta;

    double current_time;
    double before_time;
    double dt;

    double V_x;
    double V_y;
    double W;

    void odometry_cal(const std_msgs::Int16MultiArray::ConstPtr& msg);
    void cmd_vel_callback(const geometry_msgs::Twist::ConstPtr& msg);
};

Odometry::Odometry(): private_nh_("~"), r(0.065), b(0.1875), wheel_base_length(0.375),
                      xpos(0.0), ypos(0.0), theta(0.0),
                      current_time(0.0), before_time(0.0), dt(0.01),
                      V_x(0.0), V_y(0.0), W(0.0), publish_tf_(true)
{
    std::string odom_topic;
    private_nh_.param<std::string>("odom_topic", odom_topic, "odom");
    private_nh_.param<bool>("publish_tf", publish_tf_, true);

    rpm_sub_ = nh_.subscribe("rpm", 10, &Odometry::odometry_cal, this);
    publisher_ = nh_.advertise<nav_msgs::Odometry>(odom_topic, 10);
    cmd_vel_sub_ = nh_.subscribe("cmd_vel", 10, &Odometry::cmd_vel_callback, this);
    tfb_ = std::make_shared<tf2_ros::TransformBroadcaster>();
}

void Odometry::odometry_cal(const std_msgs::Int16MultiArray::ConstPtr& msg)
{
    ros::Rate loop_rate(500);
    current_time = ros::Time::now().toSec();

    if (current_time != 0.0) 
    {
        dt = current_time - before_time;

        nav_msgs::Odometry odom_msg;

        double rpm_r = msg->data[0];
        double rpm_l = msg->data[1];

        double omega_l = (rpm_l * (2 * PI) / 60);
        double omega_r = (rpm_r * (2 * PI) / 60);

        double distance_l = (omega_r - omega_l) * r * dt;
        double distance_c = (omega_r + omega_l) * r * dt / 2;

        xpos += distance_c * cos(theta);
        ypos += distance_c * sin(theta);
        theta += distance_l / wheel_base_length;

        tf2::Quaternion q;
        q.setRPY(0.0, 0.0, theta);

        odom_msg.header.stamp = ros::Time(current_time);
        odom_msg.header.frame_id = "odom";
        odom_msg.child_frame_id = "base_footprint";
        odom_msg.pose.pose.position.x = xpos;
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

		// int x_covariance = 0.1;
        // int y_covariance = 0.1;
        // int yaw_covariance = 0.1;

		int x_covariance = 0.05;
        int y_covariance = 0.05;
        int yaw_covariance = 0.1;


        odom_msg.pose.covariance[0] = x_covariance;
        odom_msg.pose.covariance[7] = y_covariance;
        odom_msg.pose.covariance[14] = std::numeric_limits<double>::max();
        odom_msg.pose.covariance[21] = std::numeric_limits<double>::max();
        odom_msg.pose.covariance[28] = std::numeric_limits<double>::max();
        odom_msg.pose.covariance[35] = yaw_covariance;

        odom_msg.twist.covariance[0] = 0.1;
        odom_msg.twist.covariance[7] = 0.1;
        odom_msg.twist.covariance[14] = 1000000000;
        odom_msg.twist.covariance[21] = 1000000000;
        odom_msg.twist.covariance[28] = 1000000000;
        odom_msg.twist.covariance[35] = 0.1;

        geometry_msgs::TransformStamped odom_tf;

        odom_tf.header.stamp = odom_msg.header.stamp;
        odom_tf.header.frame_id = "odom";
        odom_tf.child_frame_id = "base_footprint";
        odom_tf.transform.translation.x = odom_msg.pose.pose.position.x;
        odom_tf.transform.translation.y = odom_msg.pose.pose.position.y;
        odom_tf.transform.translation.z = odom_msg.pose.pose.position.z;
        odom_tf.transform.rotation = odom_msg.pose.pose.orientation;

        publisher_.publish(odom_msg);
        if (publish_tf_) {
            tfb_->sendTransform(odom_tf);
        }

        before_time = current_time;
	    loop_rate.sleep();

    }

}

void Odometry::cmd_vel_callback(const geometry_msgs::Twist::ConstPtr& msg)
{
    V_x = msg->linear.x;
    V_y = msg->linear.y;
    W = msg->angular.z;
}

int main(int argc, char** argv)
{
    ros::init(argc, argv, "odometry_publisher");
    Odometry odometry;
    ros::spin();
    return 0;
}
