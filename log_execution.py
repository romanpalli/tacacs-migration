import getpass
import os
from time import localtime, strftime

LOG_FILE = "tacacs_migration_log.csv"
LOG_CODES = {
    "001": "INFO;001;main.py;Start of script",
    "002": "INFO;002;main.py;End of script",
    "003": "INFO;003;main.py;Successfully read data from CSV",
    "100": "ERROR;100;connection_manager.py;SSH Connection failed",
    "101": "ERROR;101;connection_manager.py;SSH Authentication failed",
    "102": "ERROR;102;connection_manager.py;SSH Connection failed, reason unknown",
    "103": "ERROR;103;connection_manager.py;Sending command without established SSH shell",
    "200": "WARNING;200;network_device.py;Old TACACS servers are not configured. Skipped the device",
    "201": "WARNING;201network_device.py;New TACACS servers are already configured. Skipped the device",
    "202": "INFO;202;network_device.py;Local backup file created",
    "203": "INFO;203;network_device.py;New servers configured",
    "204": "INFO;204;network_device.py;New servers grouped",
    "205": "ERROR;205;network_device.py;Test of the new TACACS Servers failed. Rollback applied",
    "206": "INFO;206;network_device.py;Test of the new TACACS Servers successful",
    "207": "INFO;207;network_device.py;AAA handled through new server-group",
    "208": "INFO;208;network_device.py;Old TACACS server and group configurations deleted",
    "209": "INFO;209;network_device.py;Running config saved to startup config",
}


class LogExecution:
    """Class to create a logfile for script execution. By creating the code creates a directory '/log' if it doesn't
    exist. It also creates for each initialization a new logfile with a timestamp."""

    def __init__(self):
        log_dir = os.path.join(os.path.dirname(os.path.realpath(__file__)), "log")
        try:
            os.makedirs(log_dir, exist_ok=True)
        except PermissionError as e:
            raise PermissionError("There was a Permission error creating the logfile") from e
        except OSError as e:
            raise OSError("There was an OS error creating the logfile") from e

        self.logfile = os.path.join(
            log_dir,
            f"{strftime('%y%m%d-%Hh%M_', localtime())}{getpass.getuser()}_{LOG_FILE}"
        )

        try:
            with open(self.logfile, 'a+') as file:
                file.write("Classification;Error-Code;File;Description;Hostname/IP")
        except PermissionError as e:
            raise PermissionError("There was a Permission error creating the logfile") from e
        except OSError as e:
            raise OSError("There was an OS error creating the logfile") from e

    def add_log(self, error_number, device=""):
        """Call this method to add an entry to the logfile, during the execution of the script.
        error_number equals the error number as a string."""
        try:
            with open(self.logfile, 'a+') as file:
                file.write(f"{strftime('%Y-%m-%d_%H:%M:%S', localtime())};{LOG_CODES[str(error_number)]};{device}\n")
        except OSError as e:
            raise OSError(f"Failed to write to logfile: {e}") from e
        except KeyError as e:
            raise ValueError(f"Invalid error_number: {error_number}") from e


script_log = LogExecution()
