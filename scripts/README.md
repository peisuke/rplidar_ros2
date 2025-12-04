# RPLidar udev Rules Setup

This directory contains scripts to set up udev rules for RPLidar devices, creating a stable `/dev/rplidar` symlink.

## What are udev rules?

udev rules help create consistent device names for USB devices. Without udev rules, your RPLidar might appear as `/dev/ttyUSB0` one day and `/dev/ttyUSB1` the next, depending on connection order. With udev rules, it will always be available as `/dev/rplidar`.

## Usage

### Method 1: Using Python script (Recommended)

```bash
# Check device status
ros2 run rplidar_ros2 setup_udev.py check

# Install udev rules  
ros2 run rplidar_ros2 setup_udev.py install

# Remove udev rules
ros2 run rplidar_ros2 setup_udev.py uninstall
```

### Method 2: Using shell scripts

```bash
# Install udev rules
bash $(ros2 pkg prefix rplidar_ros2)/share/rplidar_ros2/scripts/create_udev_rules.sh

# Remove udev rules  
bash $(ros2 pkg prefix rplidar_ros2)/share/rplidar_ros2/scripts/delete_udev_rules.sh
```

## Files

- `rplidar.rules` - udev rule file that creates `/dev/rplidar` symlink
- `setup_udev.py` - Python utility for managing udev rules
- `create_udev_rules.sh` - Shell script to install rules
- `delete_udev_rules.sh` - Shell script to remove rules

## After Installation

1. Connect your RPLidar device
2. Check that `/dev/rplidar` exists: `ls -l /dev/rplidar`
3. Use `/dev/rplidar` as the serial port in your launch files:
   ```bash
   ros2 launch rplidar_ros2 rplidar.launch.py serial_port:=/dev/rplidar
   ```

## Troubleshooting

- **Permission denied**: Make sure to run the installation scripts with sudo privileges
- **Device not found**: Check USB connection and try unplugging/reconnecting the device
- **Multiple devices**: The current rule works for devices with vendor ID `10c4` and product ID `ea60`. If you have a different RPLidar model, you may need to modify `rplidar.rules`

## Technical Details

The udev rule matches devices with:
- Vendor ID: 10c4 (Silicon Labs)  
- Product ID: ea60 (CP210x UART Bridge)
- Device type: ttyUSB*

This covers most standard RPLidar models (A1, A2, A3, S1, S2, S3, etc.).