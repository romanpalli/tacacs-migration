"""
Project: TACACS migration script for Cisco devices
Filename: main.py
Author: Roman Palli
Created: 2026-02-17
Description:
    This scripts reads a csv with Cisco devices and establishes an SSH connection to each device.
    The script adds and tests new servers before removing the obsolete configuration.
    It includes a rollback strategy and creation of a logfile.

    Fill out .env file for usernames, passwords, keys, etc.

Version: 1.0.0
"""

import data_manager
from log_execution import script_log

# Create log entry at the start of the script.
script_log.add_log("001")

# Read network devices from csv file and create objects
network_devices = data_manager.create_devices()
script_log.add_log("003")

# Loop through devices and change TACACS configuration one after one.
for device in network_devices:
    device.update_tacacs_configuration()

# Create log entry at the end of the script.
script_log.add_log("002")
