import yaml

from netmiko import ConnectHandler



def load_inventory():

    """Membaca inventory perangkat."""

    with open("inventory.yaml", "r") as file:

        return yaml.safe_load(file)



def cleanup_device(device):

    """Membersihkan konfigurasi security baseline."""

    connection = None


    try:

        connection = ConnectHandler(

            device_type=device["device_type"],
            host=device["host"],
            username=device["username"],
            password=device["password"],
            secret=device.get("secret", ""),
        )


        if device.get("secret"):

            connection.enable()


        commands = [

            "interface Ethernet0/0",

            "no ip access-group SEC_HARDEN_IN in",

            "exit",

            "no ip access-list extended SEC_HARDEN_IN",

            "interface Ethernet0/3",

            "no shutdown",

            "no description",

            "exit",

        ]


        output = connection.send_config_set(commands)


        if device.get("secret"):

            connection.save_config()


        print(

            f"[SUCCESS] {device['name']} "

            f"({device['host']})"

        )


    except Exception as error:

        print(

            f"[FAILED] {device['name']} "

            f"({device['host']}) - {error}"

        )


    finally:

        if connection:

            connection.disconnect()



def main():

    """Menjalankan cleanup pada seluruh perangkat."""

    inventory = load_inventory()


    for device in inventory:

        cleanup_device(device)



if __name__ == "__main__":

    main()
