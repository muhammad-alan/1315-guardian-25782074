import os
from netmiko import ConnectHandler

# Membaca daftar perangkat
import yaml

with open("device_vars.yaml", "r") as file:
    inventory = yaml.safe_load(file)

# Melakukan deployment secara berurutan
for node in inventory["nodes"]:

    hostname = node["hostname"]
    filename = f"generated/{hostname}.txt"

    print(f"\n========== {hostname} ==========")

    # Memastikan file konfigurasi tersedia
    if not os.path.exists(filename):
        print(f"[ERROR] File {filename} tidak ditemukan")
        continue

    try:
        # Menyiapkan parameter koneksi
        device = {
            "device_type": node["device_type"],
            "host": node["host"],
            "username": node["username"],
            "password": node["password"],
            "secret": node["secret"],
        }

        # Menghubungkan ke perangkat
        connection = ConnectHandler(**device)

        # Masuk ke privileged EXEC mode
        connection.enable()

        # Membaca konfigurasi hasil rendering
        with open(filename, "r") as config_file:
            config_commands = [
                line.strip()
                for line in config_file
                if line.strip()
            ]

        # Mengirim konfigurasi ke perangkat
        output = connection.send_config_set(config_commands)

        print(output)
        print(f"[SUCCESS] Deployment berhasil ke {hostname}")

        # Menutup koneksi
        connection.disconnect()

    except Exception as error:
        print(f"[FAILED] {hostname}: {error}")

print("\nDeployment seluruh perangkat selesai.")
