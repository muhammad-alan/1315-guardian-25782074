from netmiko import ConnectHandler

config_commands= [
    "interface ethernet0/0"
    "ip address 192.168.10.10 255.255.255.255",
    "no shutdown"
]

cisco_router = {
    "device_type": "cisco_ios",
    "host": "192.168.10.10",
    "username": "alan",
    "password": "123",
}

with ConnectHandler(**cisco_router) as net_connect:
    net_connect.enable()

    cfg_commands = [
        'interface loopback0',
        'ip address 1.1.1.1 255.255.255.255',
        'no shutdown'
    ]

    output_config = net_connect.send_config_set(cfg_commands)

    print(output_config)

    save_output = net_connect.save_config()
    print(save_output)

    save_output = net_connect.save_config()
    print(save_output)
