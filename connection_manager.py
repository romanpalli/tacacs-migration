import paramiko
import time
import os
from dotenv import load_dotenv
from log_execution import script_log

load_dotenv()

username = os.getenv("SSH_USERNAME")
password = os.getenv("SSH_PASSWORD")


class SSHConnection:
    """SSH connection handler for Cisco network devices using Paramiko."""

    def __init__(self, host, port=22, timeout=10):
        self.host = host
        self.port = port
        self.timeout = timeout
        self.client = None
        self.shell = None

    def connect(self):
        """Establish an SSH connection and create an interactive shell."""
        try:
            self.client = paramiko.SSHClient()
            self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            self.client.connect(
                hostname=self.host,
                port=self.port,
                username=username,
                password=password,
                look_for_keys=False,
                allow_agent=False,
                timeout=self.timeout
            )
            # Open an interactive shell
            self.shell = self.client.invoke_shell()
            # Optional: small delay to receive initial prompts
            time.sleep(1)
            self.clear_buffer()
            # Set terminal length to infinite
            self.send_command("terminal len 0")
        except paramiko.AuthenticationException:
            script_log.add_log(error_number="101", device=self.host)
        except paramiko.SSHException:
            script_log.add_log(error_number="100", device=self.host)
        except Exception:
            script_log.add_log(error_number="102", device=self.host)

    def clear_buffer(self):
        """Clear any existing data in the shell buffer."""
        if self.shell.recv_ready():
            self.shell.recv(65535)

    def send_command(self, command, delay=1):
        """Send a command to the device and return the output."""
        if not self.shell:
            script_log.add_log(error_number="103", device=self.host)

        self.shell.send(command + '\n')
        time.sleep(delay)  # Wait for command to execute
        output = ""
        while self.shell.recv_ready():
            output += self.shell.recv(65535).decode('utf-8')
        return output

    def close(self):
        """Close the SSH connection."""
        if self.shell:
            self.shell.close()
        if self.client:
            self.client.close()
