import yaml

from netmiko import ConnectHandler


with open('inventory.yaml', 'r') as file:

    devices = yaml.safe_load(file)


    print("===memulai morning check in system=== \n")


    for device in devices:

        if device.get('enabled') is False:

            print(

                f"[SKIP] perangkat {device['name']} "

                f"({device['host']}) dinonaktifkan. \n"

            )

            continue


        print(

            f"[CONNECTING] menghubungkan ke {device['name']} "

            f"({device['host']})..."

        )


        netmiko_device = device.copy()

        name = netmiko_device.pop('name', None)

        enabled = netmiko_device.pop('enabled', None)


        try:

            with ConnectHandler(**netmiko_device) as net_connect:

                net_connect.enable()


                output = net_connect.send_command('show version')


                ios_version = (

                    output.splitlines()[0]

                    if output

                    else "Unknown"

                )


                for line in output.splitlines():

                    if "Cisco IOS Software" in line or "version" in line:

                        ios_version = line.strip()

                        break


                print(

                    f"{name} - {device['host']} "

                    f"- IOS Version: {ios_version}"

                )


                print("-" * 50 + "\n")


        except Exception as e:

            print(

                f"[ERROR] Gagal terhubung ke {name}: {e}\n"

            )


print("===done===")
