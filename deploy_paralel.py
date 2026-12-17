import time
from concurrent.futures import ThreadPoolExecutor, as_completed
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

    """Mengirim konfigurasi ke perangkat."""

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


        return {

            "name": device["name"],

            "host": device["host"],

            "status": "Success",

            "message": "Configuration deployed successfully",

        }


    except Exception as error:

        return {

            "name": device["name"],

            "host": device["host"],

            "status": "Failed",

            "message": str(error),

        }


    finally:

        if connection:

            connection.disconnect()



def main():

    """Menjalankan deployment secara parallel."""

    inventory = load_inventory()

    policy = load_policy()


    commands = get_commands(policy)


    results = []


    start_time = time.time()


    with ThreadPoolExecutor(

        max_workers=len(inventory)

    ) as executor:


        futures = []


        for device in inventory:

            future = executor.submit(

                deploy_device,

                device,

                commands,

            )


            futures.append(future)


        for future in as_completed(futures):

            result = future.result()


            results.append(result)


            if result["status"] == "Success":

                print(

                    f"[SUCCESS] {result['name']} "

                    f"({result['host']})"

                )

            else:

                print(

                    f"[FAILED] {result['name']} "

                    f"({result['host']})"

                )

                print(

                    f"         {result['message']}"

                )


    end_time = time.time()


    duration = end_time - start_time


    success_count = sum(

        result["status"] == "Success"

        for result in results

    )


    failed_count = len(results) - success_count


    with open("security_report.txt", "w") as report:

        report.write("SECURITY DEPLOYMENT REPORT\n")

        report.write("==========================\n\n")


        for result in sorted(

            results,

            key=lambda item: item["host"],

        ):

            report.write(

                f"Node    : {result['name']}\n"

            )

            report.write(

                f"IP      : {result['host']}\n"

            )

            report.write(

                f"Status  : {result['status']}\n"

            )

            report.write(

                f"Message : {result['message']}\n"

            )

            report.write("\n")


        report.write("==========================\n")

        report.write(

            f"Success Nodes : {success_count}\n"
        )
        report.write(
            f"Failed Nodes  : {failed_count}\n"
        )
        report.write(
            f"Total Nodes   : {len(inventory)}\n"
        )
        report.write(
            f"Execution Time: {duration:.2f} seconds\n"
        )


    print("\n================================")

    print("PARALLEL DEPLOYMENT SUMMARY")

    print("================================")

    print(f"Success Nodes : {success_count}")

    print(f"Failed Nodes  : {failed_count}")

    print(f"Total Nodes   : {len(inventory)}")

    print(f"Execution Time: {duration:.2f} seconds")

    print("================================")



if __name__ == "__main__":

    main()
