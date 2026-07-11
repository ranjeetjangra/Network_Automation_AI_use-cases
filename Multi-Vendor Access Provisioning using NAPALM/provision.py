import yaml
import argparse
import pynetbox
from jinja2 import Template
from napalm import get_network_driver
from pydantic import BaseModel, IPvAnyAddress, Field

# Schema Validation
class DeviceSchema(BaseModel):
    name: str
    ip: IPvAnyAddress
    platform: str

def get_netbox_data(nb, device_name):
    dev = nb.dcim.devices.get(name=device_name)
    if not dev or not dev.primary_ip:
        return None
    return DeviceSchema(
        name=dev.name,
        ip=dev.primary_ip.address.split('/')[0],
        platform=dev.platform.slug
    )

def main(dry_run):
    with open('devices.yaml', 'r') as f:
        manifest = yaml.safe_load(f)
    nb = pynetbox.api('http://192.168.98.100', token='YOUR_TOKEN')

    for target in manifest['targets']:
        data = get_netbox_data(nb, target['name'])
        if not data: continue

        # Logic: Get available interfaces from NetBox
        available_intfs = nb.dcim.interfaces.filter(device_id=data.name, status='planned', connected=False)[:5]
        intf_data = [{'name': i.name, 'desc': f'Srv_{i.name}', 'vlan': 10} for i in available_intfs]

        # Render Template
        with open('interface_config.j2', 'r') as f:
            template = Template(f.read())
        config = template.render(interfaces=intf_data)

        # NAPALM Execution
        driver = get_network_driver(data.platform)
        device = driver(str(data.ip), 'admin', 'password')
        
        try:
            device.open()
            device.load_merge_candidate(config=config)
            diff = device.compare_config()
            
            if diff:
                print(f"--- Changes for {data.name} --- \n{diff}")
                if not dry_run:
                    device.commit_config()
                    print("Commit successful.")
                else:
                    print("Dry-run: Changes not committed.")
            else:
                print(f"No changes for {data.name}")
        except Exception as e:
            print(f"Error on {data.name}: {e}")
        finally:
            device.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true', help="Run in dry-run mode")
    args = parser.parse_args()
    main(dry_run=args.check)