import pandas as pd
import ipaddress
from network_device import NetworkDevice

CSV_FILE = "devicelist.csv"


class InvalidIPAddressError(Exception):
    pass


def _is_valid_ipv4(address):
    """
    Returns True if the given string is a valid IPv4 address.
    """
    try:
        return isinstance(ipaddress.ip_address(address), ipaddress.IPv4Address)
    except ValueError:
        return False


def _read_from_csv():
    """
    Reads the CSV file and returns a pandas dataframe
    """
    return pd.read_csv(CSV_FILE, sep=";")


def create_devices():
    """
    Call this function to read data from the CSV. It returns a list with network device objects.
    """
    device_data = _read_from_csv()

    device_list = []
    for index, row in device_data.iterrows():
        if not _is_valid_ipv4(row["IP"]):
            raise InvalidIPAddressError("At least one of the provided IP addresses in the CSV is invalid.")

        device_list.append(NetworkDevice(hostname=row["HOSTNAME"], ip_address=row["IP"]))

    return device_list
