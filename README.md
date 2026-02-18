Description:
This scripts reads a csv with Cisco devices and establishes an SSH connection to each device.
The script adds and tests new servers before removing the obsolete configuration.
It includes a rollback strategy and creation of a logfile.

Please fill out the following files before executing the script:
devicelist.csv
.env

<b>Limitations:</b>
  Different variations of Cisco IOS use different syntax to configure TACACS servers.
  This script only supports configurations, where the AAA servers are added to a server group. It also only supports IPv4 configs.
  The script adds Authentication Authorization and Accounting.

Example configuration:
aaa authorization exec default group <group-name>
aaa accounting system default start-stop group <group-name>
aaa accounting exec default start-stop group <group-name>
aaa accounting commands 15 default start-stop group <group-name>

tacacs server <server-name-1>
  address ipv4 <X.X.X.X>
  key <key>

tacacs server <server-name-2>
  address ipv4 <X.X.X.X>
  key <key>

aaa group server tacacs+ <group-name>
  server name <server-name-1>
  server name <server-name-2>

Explanation of files:
main.py -> Run this file to execute the script. It triggers the process.
data_manager.py -> Reads your data from the devicelist.csv files and checks if the IPv4 addresses are valid.
network_device.py -> Class to create a device object. Methods to update the AAA and TACACS configurations.
log_execution.py -> Class to create a logging object. Contains a Method that writes a logfile throughout the execution of the script.
connection_manager.py -> Class to create a SSH session to the Cisco device with the module Paramiko. Methods to establish / terminate the session and send commands.
