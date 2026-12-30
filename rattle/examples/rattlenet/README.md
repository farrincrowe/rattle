# RattleNet

Calculate IPv4 subnet ranges offline. From the repository's inner `rattle/` directory, run

```sh
bazel run //examples/rattlenet -- 192.168.1.19/24
bazel-bin/examples/rattlenet/rattlenet 192.168.1.19/24 192.168.1.107/24 192.168.1.221/24
```

Supply one or more decimal IPv4 addresses with explicit prefixes from 0 to 32.
Each field must be written without leading zeros. Invalid input exits with
status 2 before printing any groups. Groups use the exact network and prefix,
in order of first appearance. Repeated entries count separately.

For a larger inventory, put one CIDR per line in a text file and use Bash

```bash
mapfile -t addresses < inventory.txt
bazel-bin/examples/rattlenet/rattlenet "${addresses[@]}"
```

The usable host count describes subnet capacity. It includes addresses that may
already be assigned or reserved by DHCP. RattleNet never queries devices.
A /31 has two point-to-point endpoints and a /32 has one address. Neither
reports a directed broadcast.

## Verification

The total parser functions check arithmetic and bounds. Octets are u8 values
and a successful parse guarantees a prefix of at most 32. The packing contract
specifies big-endian address order. For prefix p the wildcard is the integer
quotient of (2^32 − 1) by 2^p. The subnet contracts specify its complement,
the network and upper addresses by bitwise AND and OR, the host endpoint
bits, and the usable count. A 64-bit intermediate accommodates /0.

The output formatting and grouping are tested at runtime. The formal contracts
do not specify the full input grammar or the text printed by the CLI.

```sh
bazel test //examples/rattlenet:all
bazel build //examples/rattlenet
python3 examples/rattlenet/check.py
```

The Python test compares the executable with the standard library's ipaddress
module. It includes every prefix, mixed batches and invalid inputs.
