/*
 *  RPLIDAR ROS2 NODE
 *
 *  Copyright (c) 2009 - 2014 RoboPeak Team
 *  http://www.robopeak.com
 *  Copyright (c) 2014 - 2016 Shanghai Slamtec Co., Ltd.
 *  http://www.slamtec.com
 *
 */
/*
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions are met:
 *
 * 1. Redistributions of source code must retain the above copyright notice,
 *    this list of conditions and the following disclaimer.
 *
 * 2. Redistributions in binary form must reproduce the above copyright notice,
 *    this list of conditions and the following disclaimer in the documentation
 *    and/or other materials provided with the distribution.
 *
 * THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
 * AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO,
 * THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR
 * PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR
 * CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL,
 * EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO,
 * PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS;
 * OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY,
 * WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR
 * OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE,
 * EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
 *
 */

#include "rclcpp/rclcpp.hpp"
#include "sensor_msgs/msg/laser_scan.hpp"
#include "std_srvs/srv/empty.hpp"
#include "sl_lidar.h"
#include <thread>
#include <chrono>

#ifndef _countof
#define _countof(_Array) (int)(sizeof(_Array) / sizeof(_Array[0]))
#endif

#define DEG2RAD(x) ((x)*M_PI/180.)

using namespace sl;

class RPLidarNode : public rclcpp::Node
{
public:
    RPLidarNode() : Node("rplidar_node"), drv(nullptr)
    {
        scan_pub = this->create_publisher<sensor_msgs::msg::LaserScan>("scan", rclcpp::QoS(rclcpp::KeepLast(10)));
        
        start_motor_service = this->create_service<std_srvs::srv::Empty>(
            "start_motor", 
            std::bind(&RPLidarNode::start_motor, this, std::placeholders::_1, std::placeholders::_2));
            
        stop_motor_service = this->create_service<std_srvs::srv::Empty>(
            "stop_motor", 
            std::bind(&RPLidarNode::stop_motor, this, std::placeholders::_1, std::placeholders::_2));

        this->declare_parameter("serial_port", "/dev/ttyUSB0");
        this->declare_parameter("serial_baudrate", 256000);
        this->declare_parameter("frame_id", "laser");
        this->declare_parameter("inverted", false);
        this->declare_parameter("angle_compensate", true);
        this->declare_parameter("scan_frequency", 10.0);

        serial_port = this->get_parameter("serial_port").as_string();
        serial_baudrate = this->get_parameter("serial_baudrate").as_int();
        frame_id = this->get_parameter("frame_id").as_string();
        inverted = this->get_parameter("inverted").as_bool();
        angle_compensate = this->get_parameter("angle_compensate").as_bool();
        scan_frequency = this->get_parameter("scan_frequency").as_double();

        RCLCPP_INFO(this->get_logger(), "RPLIDAR running on port %s at %d baud", serial_port.c_str(), serial_baudrate);

        drv = *sl::createLidarDriver();
        if (!drv) {
            RCLCPP_ERROR(this->get_logger(), "Failed to create LIDAR driver instance");
            return;
        }

        if (!connect_lidar()) {
            RCLCPP_ERROR(this->get_logger(), "Cannot connect to LIDAR");
            return;
        }

        if (!print_device_info()) {
            RCLCPP_ERROR(this->get_logger(), "Failed to print device info");
            return;
        }

        if (!check_device_health()) {
            RCLCPP_ERROR(this->get_logger(), "LIDAR device health check failed");
            return;
        }

        start_scan_motor();
        
        // Wait for motor to start up like SDK does
        std::this_thread::sleep_for(std::chrono::milliseconds(500));
        
        scan_timer = this->create_wall_timer(
            std::chrono::milliseconds(100),
            std::bind(&RPLidarNode::scan_timer_callback, this));
    }

    ~RPLidarNode()
    {
        if (drv) {
            drv->stop();
            drv->setMotorSpeed(0);
            drv->disconnect();
            delete drv;
        }
    }

private:
    bool connect_lidar()
    {
        // Use exact same connection logic as SDK
        sl::IChannel* _channel = (*sl::createSerialPortChannel(serial_port, serial_baudrate));
        if (SL_IS_OK((drv)->connect(_channel))) {
            // Try to get device info to verify connection like SDK does
            sl_lidar_response_device_info_t devinfo;
            auto op_result = drv->getDeviceInfo(devinfo);
            
            if (SL_IS_OK(op_result)) {
                RCLCPP_INFO(this->get_logger(), "Connected to LIDAR");
                return true;
            } else {
                RCLCPP_ERROR(this->get_logger(), "Failed to verify connection with getDeviceInfo");
                return false;
            }
        } else {
            RCLCPP_ERROR(this->get_logger(), "Failed to connect to LIDAR");
            return false;
        }
    }

    bool print_device_info()
    {
        sl_lidar_response_device_info_t devinfo;
        auto result = drv->getDeviceInfo(devinfo);
        
        if (result != SL_RESULT_OK) {
            RCLCPP_ERROR(this->get_logger(), "Failed to get device info");
            return false;
        }

        // Print device information exactly like SDK does
        printf("SLAMTEC LIDAR S/N: ");
        for (int pos = 0; pos < 16; ++pos) {
            printf("%02X", devinfo.serialnum[pos]);
        }
        printf("\n");
        
        printf("Firmware Ver: %d.%02d\n", 
               devinfo.firmware_version >> 8, devinfo.firmware_version & 0xFF);
        printf("Hardware Rev: %d\n", (int)devinfo.hardware_version);

        return true;
    }

    bool check_device_health()
    {
        // Use exact same health check logic as SDK
        sl_lidar_response_device_health_t healthinfo;
        auto op_result = drv->getHealth(healthinfo);
        
        if (SL_IS_OK(op_result)) { // Use SDK macro like original
            RCLCPP_INFO(this->get_logger(), "SLAMTEC Lidar health status : %d", healthinfo.status);
            if (healthinfo.status == SL_LIDAR_STATUS_ERROR) {
                RCLCPP_ERROR(this->get_logger(), "Error, slamtec lidar internal error detected. Please reboot the device to retry.");
                // Enable the following code if you want slamtec lidar to be reboot by software
                // drv->reset();
                return false;
            } else {
                return true;
            }
        } else {
            RCLCPP_ERROR(this->get_logger(), "Error, cannot retrieve the lidar health code: %x", op_result);
            return false;
        }
    }

    void start_scan_motor()
    {
        drv->setMotorSpeed();
        // Use same parameters as SDK: startScan(0,1) -> startScan(false, true)
        auto result = drv->startScan(0, 1);
        if (result != SL_RESULT_OK) {
            RCLCPP_ERROR(this->get_logger(), "Failed to start scan");
        }
    }

    void scan_timer_callback()
    {
        // Use exact same data grabbing logic as SDK
        sl_lidar_response_measurement_node_hq_t nodes[8192];
        size_t count = _countof(nodes); // Use SDK macro
        
        auto op_result = drv->grabScanDataHq(nodes, count);
        
        if (SL_IS_OK(op_result)) { // Use SDK macro
            drv->ascendScanData(nodes, count); // SDK calls this - CRITICAL!
            auto start_scan_time = this->now();
            publishScan(nodes, count, start_scan_time);
        } else {
            RCLCPP_WARN(this->get_logger(), "Failed to grab scan data: %x", op_result);
        }
    }

    void publishScan(sl_lidar_response_measurement_node_hq_t* nodes, size_t node_count, rclcpp::Time start)
    {
        sensor_msgs::msg::LaserScan scan_msg;
        
        scan_msg.header.stamp = start;
        scan_msg.header.frame_id = frame_id;
        scan_msg.angle_min = 0.0;
        scan_msg.angle_max = 2.0 * M_PI;
        scan_msg.angle_increment = (scan_msg.angle_max - scan_msg.angle_min) / 360.0;
        scan_msg.time_increment = 0.0;
        scan_msg.scan_time = 1.0 / scan_frequency;
        scan_msg.range_min = 0.15;
        scan_msg.range_max = 8.0;

        scan_msg.ranges.resize(360);
        scan_msg.intensities.resize(360);
        
        for (auto& range : scan_msg.ranges) {
            range = std::numeric_limits<float>::infinity();
        }
        for (auto& intensity : scan_msg.intensities) {
            intensity = 0.0;
        }

        for (size_t i = 0; i < node_count; i++) {
            float read_value = (float)nodes[i].dist_mm_q2 / 4.0f / 1000.0f;
            float angle = (float)((nodes[i].angle_z_q14 * 90.f) / 16384.f) * (M_PI / 180.0f);
            
            if (inverted) {
                angle = 2.0 * M_PI - angle;
            }

            int index = (int)((angle - scan_msg.angle_min) / scan_msg.angle_increment);
            if (index >= 0 && index < 360) {
                if (read_value > scan_msg.range_min && read_value < scan_msg.range_max) {
                    scan_msg.ranges[index] = read_value;
                }
                scan_msg.intensities[index] = (float)nodes[i].quality;
            }
        }

        scan_pub->publish(scan_msg);
    }

    void start_motor(const std::shared_ptr<std_srvs::srv::Empty::Request> request,
                     std::shared_ptr<std_srvs::srv::Empty::Response> response)
    {
        (void)request;
        (void)response;
        
        if (drv) {
            drv->setMotorSpeed();
            RCLCPP_INFO(this->get_logger(), "Motor started");
        }
    }

    void stop_motor(const std::shared_ptr<std_srvs::srv::Empty::Request> request,
                    std::shared_ptr<std_srvs::srv::Empty::Response> response)
    {
        (void)request;
        (void)response;
        
        if (drv) {
            drv->setMotorSpeed(0);
            RCLCPP_INFO(this->get_logger(), "Motor stopped");
        }
    }

    // ROS2 specific members
    rclcpp::Publisher<sensor_msgs::msg::LaserScan>::SharedPtr scan_pub;
    rclcpp::Service<std_srvs::srv::Empty>::SharedPtr start_motor_service;
    rclcpp::Service<std_srvs::srv::Empty>::SharedPtr stop_motor_service;
    rclcpp::TimerBase::SharedPtr scan_timer;

    // LIDAR specific members
    ILidarDriver* drv;
    std::string serial_port;
    int serial_baudrate;
    std::string frame_id;
    bool inverted;
    bool angle_compensate;
    double scan_frequency;
};

int main(int argc, char** argv)
{
    rclcpp::init(argc, argv);
    auto node = std::make_shared<RPLidarNode>();
    rclcpp::spin(node);
    rclcpp::shutdown();
    return 0;
}