#!/bin/bash

echo "remap the device serial port(ttyUSBX) to rplidar"
echo "rplidar usb connection as /dev/rplidar , check it using the command : ls -l /dev|grep ttyUSB"
echo "start copy rplidar.rules to /etc/udev/rules.d/"

# Get the package path using ROS2 command
PACKAGE_PATH=$(ros2 pkg prefix rplidar_ros2)
if [ $? -ne 0 ]; then
    echo "Error: Could not find rplidar_ros2 package. Make sure it is installed and sourced."
    exit 1
fi

RULES_PATH="$PACKAGE_PATH/share/rplidar_ros2/scripts/rplidar.rules"

echo "Using rules file: $RULES_PATH"

if [ ! -f "$RULES_PATH" ]; then
    echo "Error: Rules file not found at $RULES_PATH"
    exit 1
fi

echo "Copying rules file to /etc/udev/rules.d/"
sudo cp "$RULES_PATH" /etc/udev/rules.d/

echo " "
echo "Restarting udev"
echo ""
sudo service udev reload
sudo service udev restart
sudo udevadm control --reload && sudo udevadm trigger

echo "finish"
echo "Your RPLidar should now be available as /dev/rplidar"
echo "You can check with: ls -l /dev/rplidar"