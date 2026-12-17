import time


import yaml

from netmiko import ConnectHandler



def load_inventory():

    """Membaca inventory perangkat."""

    with open("inventory.yaml", "r") as file:

        return yaml.safe_load(file)



def load_policy():

    """Membaca security policy."""

    with open("security_policy.yaml", "r") as file:

        return yaml.safe_load(file)



def get_commands(policy):

    """Mengambil seluruh command dari security policy."""

    commands = []


    for section in policy["security_policy"].values():

        commands.extend(section)


    return commands

def deploy_device(device, commands):
    """Mengirim konfigurasi ke satu perangkat."""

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

        connection.send_config_set(commands)

        if device.get("secret"):

            connection.save_config()

        print(

            f"[SUCCESS] {device['name']} "

            f"({device['host']})"
        )


        return True


    except Exception as error:

        print(

            f"[FAILED] {device['name']} "

            f"({device['host']}) - {error}"

        )

        return False

    finally:

        if connection:

            connection.disconnect()



def main():

    """Menjalankan deployment secara serial."""

    inventory = load_inventory()

    policy = load_policy()


    commands = get_commands(policy)


    success_count = 0


    start_time = time.time()


    for device in inventory:

        result = deploy_device(device, commands)


        if result:

            success_count += 1


    end_time = time.time()


    duration = end_time - start_time


    print("\n================================")

    print("SERIAL DEPLOYMENT SUMMARY")

    print("================================")

    print(f"Success Nodes : {success_count}")

    print(f"Total Nodes   : {len(inventory)}")

    print(f"Execution Time: {duration:.2f} seconds")

    print("================================")



if __name__ == "__main__":

    main()
