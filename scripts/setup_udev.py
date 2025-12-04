#!/usr/bin/env python3

"""
RPLidar udev rules setup utility for ROS2.

This script helps install and uninstall udev rules for RPLidar devices
to create a stable /dev/rplidar symlink.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
from ament_index_python.packages import get_package_share_directory

def run_command(cmd, check=True):
    """Run a shell command and return the result."""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, check=check)
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.CalledProcessError as e:
        return False, e.stdout, e.stderr

def install_udev_rules():
    """Install RPLidar udev rules."""
    print("Installing RPLidar udev rules...")
    
    try:
        # Get package path
        pkg_path = get_package_share_directory('rplidar_ros2')
        rules_src = os.path.join(pkg_path, 'scripts', 'rplidar.rules')
        rules_dst = '/etc/udev/rules.d/rplidar.rules'
        
        print(f"Source: {rules_src}")
        print(f"Destination: {rules_dst}")
        
        if not os.path.exists(rules_src):
            print(f"Error: Rules file not found at {rules_src}")
            return False
        
        # Copy rules file (requires sudo)
        cmd = f"sudo cp '{rules_src}' '{rules_dst}'"
        success, stdout, stderr = run_command(cmd)
        
        if not success:
            print(f"Error copying rules file: {stderr}")
            return False
        
        print("Rules file copied successfully")
        
        # Reload udev
        print("Reloading udev...")
        commands = [
            "sudo service udev reload",
            "sudo service udev restart", 
            "sudo udevadm control --reload && sudo udevadm trigger"
        ]
        
        for cmd in commands:
            success, stdout, stderr = run_command(cmd)
            if not success:
                print(f"Warning: Command failed: {cmd}")
                print(f"Error: {stderr}")
        
        print("Installation complete!")
        print("Your RPLidar should now be available as /dev/rplidar")
        print("Check with: ls -l /dev/rplidar")
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False

def uninstall_udev_rules():
    """Uninstall RPLidar udev rules."""
    print("Uninstalling RPLidar udev rules...")
    
    rules_path = '/etc/udev/rules.d/rplidar.rules'
    
    if not os.path.exists(rules_path):
        print(f"Warning: Rules file {rules_path} does not exist")
    else:
        # Remove rules file
        cmd = f"sudo rm '{rules_path}'"
        success, stdout, stderr = run_command(cmd)
        
        if not success:
            print(f"Error removing rules file: {stderr}")
            return False
        
        print("Rules file removed successfully")
    
    # Reload udev
    print("Reloading udev...")
    commands = [
        "sudo service udev reload",
        "sudo service udev restart",
        "sudo udevadm control --reload && sudo udevadm trigger"
    ]
    
    for cmd in commands:
        success, stdout, stderr = run_command(cmd)
        if not success:
            print(f"Warning: Command failed: {cmd}")
            print(f"Error: {stderr}")
    
    print("Uninstallation complete!")
    return True

def check_device():
    """Check if RPLidar device is connected."""
    print("Checking for RPLidar device...")
    
    # Check for /dev/rplidar
    if os.path.exists('/dev/rplidar'):
        print("✓ /dev/rplidar exists")
        # Get device info
        success, stdout, stderr = run_command("ls -l /dev/rplidar")
        if success:
            print(f"Device info: {stdout.strip()}")
    else:
        print("✗ /dev/rplidar not found")
    
    # Check for ttyUSB devices
    success, stdout, stderr = run_command("ls /dev/ttyUSB* 2>/dev/null")
    if success and stdout.strip():
        print(f"Available ttyUSB devices: {stdout.strip()}")
    else:
        print("No ttyUSB devices found")

def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ['install', 'uninstall', 'check']:
        print("Usage: setup_udev.py [install|uninstall|check]")
        print("  install   - Install RPLidar udev rules")
        print("  uninstall - Remove RPLidar udev rules") 
        print("  check     - Check device status")
        sys.exit(1)
    
    action = sys.argv[1]
    
    if action == 'install':
        success = install_udev_rules()
        sys.exit(0 if success else 1)
    elif action == 'uninstall':
        success = uninstall_udev_rules()
        sys.exit(0 if success else 1)
    elif action == 'check':
        check_device()
        sys.exit(0)

if __name__ == '__main__':
    main()