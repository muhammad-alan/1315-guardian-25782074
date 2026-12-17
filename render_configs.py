import os
import yaml
from jinja2 import Environment, FileSystemLoader

# Menentukan lokasi folder template
env = Environment(
    loader=FileSystemLoader("."),
    trim_blocks=True,
    lstrip_blocks=True
)

# Memuat template Jinja2
template = env.get_template("config_template.j2")

# Membaca data perangkat dari YAML
with open("device_vars.yaml", "r") as file:
    inventory = yaml.safe_load(file)

# Membuat folder generated jika belum tersedia
os.makedirs("generated", exist_ok=True)

# Melakukan rendering untuk setiap perangkat
for node in inventory["nodes"]:
    config = template.render(**node)

    # Menyimpan hasil konfigurasi
    filename = f"generated/{node['hostname']}.txt"

    with open(filename, "w") as file:
        file.write(config.strip() + "\n")

    print(f"[SUCCESS] Configuration generated: {filename}")

print("\nRendering selesai.")
