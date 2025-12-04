#!/bin/bash

echo "delete remap the device serial port(ttyUSBX) to rplidar"
echo "sudo rm /etc/udev/rules.d/rplidar.rules"

if [ ! -f "/etc/udev/rules.d/rplidar.rules" ]; then
    echo "Warning: /etc/udev/rules.d/rplidar.rules does not exist"
else
    sudo rm /etc/udev/rules.d/rplidar.rules
    echo "Rules file removed successfully"
fi

echo " "
echo "Restarting udev"
echo ""
sudo service udev reload
sudo service udev restart
sudo udevadm control --reload && sudo udevadm trigger

echo "finish delete"
echo "RPLidar udev rules have been removed"