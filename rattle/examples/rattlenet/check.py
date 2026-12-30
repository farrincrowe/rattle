"""Offline differential tests against Python's IPv4 implementation."""
from ipaddress import IPv4Interface
from pathlib import Path
from random import Random
from subprocess import run

EXE = Path(__file__).resolve().parents[2] / "bazel-bin/examples/rattlenet/rattlenet"


def check(*inputs):
    groups = {}
    for item in inputs:
        address = IPv4Interface(item)
        groups.setdefault(address.network, []).append(address)
    lines = ["RattleNet IPv4"]
    if len(inputs) > 1:
        lines.append(f"Addresses: {len(inputs)} | Subnets: {len(groups)}")
    for net, members in groups.items():
        if len(inputs) > 1:
            lines.append("")
        lines.extend(f"Address: {member}" for member in members)
        edge = int(net.prefixlen < 31)
        lines.extend([
            f"Mask: {net.netmask}",
            f"Network: {net.network_address}",
            f"Broadcast: {net.broadcast_address if edge else 'N/A'}",
            f"First host: {net.network_address + edge}",
            f"Last host: {net.broadcast_address - edge}",
            f"Usable hosts: {net.num_addresses - 2 * edge}",
        ])
    result = run([EXE, *inputs], capture_output=True, timeout=5)
    expected = ("\n".join(lines) + "\n").encode()
    if result.returncode or result.stderr or result.stdout != expected:
        raise AssertionError((inputs, result, expected))


def reject(*inputs):
    result = run([EXE, *inputs], capture_output=True, timeout=5)
    if result.returncode != 2 or result.stdout or not result.stderr:
        raise AssertionError((inputs, result))


rng = Random(42)
for prefix in range(33):
    for ip in [0, 2**32 - 1, 0xc0a80113, rng.getrandbits(32), rng.getrandbits(32)]:
        check(str(IPv4Interface((ip, prefix))))
print("165 IPv4 cases passed across /0 through /32")

check("192.168.1.19/24", "192.168.1.107/24", "192.168.1.221/24")
check(*(f"192.168.{i % 3}.{i}/24" for i in range(1, 65)))
check("10.0.0.1/24", "10.0.0.1/25", "10.0.0.1/24", "10.0.0.130/25")
print("Three batch cases passed including 64 generated addresses")

reject()
invalid = [
    "", "1.2.3.4", "1.2.3/24", "1..3.4/24", "1.2.3.4.5/24",
    "256.0.0.1/32", "1.2.3.999/24", "01.2.3.4/0", "1.2.3.4/00",
    "1.2.3.4/33", "1.2.3.4/-1", "1.2.3.4/", "1.2.3.4/1/1",
    "1.2.3.4/24 ", "::1/128", "a.b.c.d/8", "1.2.3.4/" + "9" * 500,
]
for item in invalid:
    reject("192.168.1.19/24", item)
print(f"{len(invalid) + 1} invalid invocations rejected with no partial report")
