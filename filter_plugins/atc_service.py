"""Calculate IPv4 addressing for an ATC customer service."""

from ipaddress import IPv4Network

from ansible.errors import AnsibleFilterError


def service_addressing(prefix, existing_prefixes):
    message = "Enter a canonical IPv4 /24 network, for example 172.31.3.0/24."
    if not isinstance(prefix, str):
        raise AnsibleFilterError(message)

    try:
        network = IPv4Network(prefix, strict=True)
    except ValueError as exc:
        raise AnsibleFilterError(message) from exc

    if network.prefixlen != 24 or prefix != str(network):
        raise AnsibleFilterError(message)

    try:
        client_networks = [IPv4Network(value, strict=True) for value in existing_prefixes]
    except ValueError as exc:
        raise AnsibleFilterError("Configure valid IPv4 client prefixes in vars/atc_lab.yml.") from exc

    if [str(client_network) for client_network in client_networks] != existing_prefixes:
        raise AnsibleFilterError("Configure client prefixes in canonical CIDR notation.")

    client_1, client_2 = client_networks
    if client_1.overlaps(client_2):
        raise AnsibleFilterError("The BGP omission demo requires distinct, non-overlapping client prefixes.")
    if any(network.overlaps(client_network) for client_network in client_networks):
        raise AnsibleFilterError("The new service subnet overlaps an existing client prefix.")

    return {
        "prefix": str(network),
        "network": str(network.network_address),
        "gateway": str(network.network_address + 1),
        "netmask": str(network.netmask),
    }


class FilterModule:
    def filters(self):
        return {"atc_service_addressing": service_addressing}
