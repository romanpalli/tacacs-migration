import os
from dotenv import load_dotenv
from log_execution import script_log
import connection_manager

load_dotenv()
# Old TACACS server data
OLD_TACACS_SRV_NAME_1 = os.getenv("OLD_TACACS_SRV_NAME_1")
OLD_TACACS_SRV_NAME_2 = os.getenv("OLD_TACACS_SRV_NAME_2")
OLD_AAA_GROUP_NAME = os.getenv("OLD_AAA_GROUP_NAME")

# New TACACS server data
NEW_TACACS_SRV_NAME_1 = os.getenv("NEW_TACACS_SRV_NAME_1")
NEW_TACACS_SRV_NAME_2 = os.getenv("NEW_TACACS_SRV_NAME_2")
NEW_TACACS_IP_1 = os.getenv("NEW_TACACS_IP_1")
NEW_TACACS_IP_2 = os.getenv("NEW_TACACS_IP_2")
NEW_TACACS_KEY = os.getenv("NEW_TACACS_KEY")
NEW_AAA_GROUP_NAME = os.getenv("NEW_AAA_GROUP_NAME")

# Credentials
username = os.getenv("SSH_USERNAME")
password = os.getenv("SSH_PASSWORD")


class NetworkDevice:
    """Use this class to create network device objects."""

    def __init__(self, hostname, ip_address):
        self.hostname = hostname
        self.ip_address = ip_address

    def _old_tacacs_exists(self, ssh_connection):
        """Check if any old TACACS Server configurations are on the device"""
        output = ssh_connection.send_command("show run | section tacacs")
        if f"aaa group server tacacs+ {OLD_TACACS_SRV_NAME_1}" in output \
                or f"aaa group server tacacs+ {OLD_TACACS_SRV_NAME_2}" in output:
            return True
        else:
            return False

    def _new_tacacs_exists(self, ssh_connection):
        """Check if the new TACACS servers are already configured"""
        output = ssh_connection.send_command("show run | section tacacs")
        if f"aaa group server tacacs+ {NEW_TACACS_SRV_NAME_1}" in output \
                or f"aaa group server tacacs+ {NEW_TACACS_SRV_NAME_2}" in output:
            return True
        else:
            return False

    def _create_backup(self, ssh_connection):
        """Create a backup in the local Flash of the device."""
        flash_content = ssh_connection.send_command("show flash:")
        if "running-config-backup.txt" in flash_content:
            self._delete_backup_file(ssh_connection)
        ssh_connection.send_command("copy running-config flash:running-config-backup.txt")

    def _add_new_servers(self, ssh_connection):
        """Add new TACACS Servers."""
        # Add primary server
        ssh_connection.send_command("configure terminal")
        ssh_connection.send_command(f"tacacs server {NEW_TACACS_SRV_NAME_1}")
        ssh_connection.send_command(f"address ipv4 {NEW_TACACS_IP_1}")
        ssh_connection.send_command(f"key {NEW_TACACS_KEY}")

        # Add backup server
        ssh_connection.send_command(f"tacacs server {NEW_TACACS_SRV_NAME_2}")
        ssh_connection.send_command(f"address ipv4 {NEW_TACACS_IP_2}")
        ssh_connection.send_command(f"key {NEW_TACACS_KEY}")

    def _create_new_group(self, ssh_connection):
        """Create a AAA group and add the new servers"""
        ssh_connection.send_command("configure terminal")
        ssh_connection.send_command(f"aaa group server tacacs+ {NEW_AAA_GROUP_NAME}")
        ssh_connection.send_command(f"server name {NEW_TACACS_SRV_NAME_1}")
        ssh_connection.send_command(f"server name {NEW_TACACS_SRV_NAME_2}")

    def _roll_back(self, ssh_connection):
        """Roll back and the old configuration from the flash drive."""
        ssh_connection.send_command("do configure replace flash:running-config-backup.txt force")

    def _test_group(self, ssh_connection):
        """Test if the new AAA authentications with the new groups are successful."""
        output = ssh_connection.send_command(f"do test aaa group {NEW_AAA_GROUP_NAME} {username} {password} legacy")
        if not "successfully authenticated" in output:
            return False
        else:
            return True

    def _apply_new_defaults(self, ssh_connection):
        """Change AAA to new tacacs group"""
        ssh_connection.send_command("configure terminal")
        ssh_connection.send_command(f"aaa authorization exec default group {NEW_AAA_GROUP_NAME}")
        ssh_connection.send_command(f"aaa accounting system default start-stop group {NEW_AAA_GROUP_NAME}")
        ssh_connection.send_command(f"aaa accounting exec default start-stop group {NEW_AAA_GROUP_NAME}")
        ssh_connection.send_command(f"aaa accounting commands 15 default start-stop group {NEW_AAA_GROUP_NAME}")

    def _remove_old_config(self, ssh_connection):
        """Decomission obsolete configurations."""
        ssh_connection.send_command("configure terminal")
        ssh_connection.send_command(f"no tacacs server {OLD_TACACS_SRV_NAME_1}")
        ssh_connection.send_command(f"no tacacs server {OLD_TACACS_SRV_NAME_2}")
        ssh_connection.send_command(f"no aaa group server tacacs+ {OLD_AAA_GROUP_NAME}")
        ssh_connection.send_command("end")

    def _save(self, ssh_connection):
        """Save running configuration to start-up configuration."""
        ssh_connection.send_command(command="write", delay=15)

    def _delete_backup_file(self, ssh_connection):
        """Delete backup configuration from flash."""
        ssh_connection.send_command("delete /force flash:running-config-backup.txt")

    def update_tacacs_configuration(self):
        """
        Call this method to update the TACACS servers.
        In case the script execution fails, an automatic rollback is applied.
        """
        ssh = connection_manager.SSHConnection(host=self.ip_address)
        ssh.connect()
        try:

            if not self._old_tacacs_exists(ssh):
                script_log.add_log(error_number="200", device=self.hostname)
                return

            if self._new_tacacs_exists(ssh):
                script_log.add_log(error_number="201", device=self.hostname)
                return

            self._create_backup(ssh)
            script_log.add_log(error_number="202", device=self.hostname)

            self._add_new_servers(ssh)
            script_log.add_log(error_number="203", device=self.hostname)

            self._create_new_group(ssh)
            script_log.add_log(error_number="204", device=self.hostname)

            if not self._test_group(ssh):
                self._roll_back(ssh)
                script_log.add_log(error_number="205", device=self.hostname)
                return
            else:
                script_log.add_log(error_number="206", device=self.hostname)

            self._apply_new_defaults(ssh)
            script_log.add_log(error_number="207", device=self.hostname)

            self._remove_old_config(ssh)
            script_log.add_log(error_number="208", device=self.hostname)

            self._save(ssh)
            script_log.add_log(error_number="209", device=self.hostname)

        finally:
            ssh.close()
