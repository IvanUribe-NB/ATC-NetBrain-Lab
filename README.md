# ATC New Customer Service

Launch an AAP job, enter a new service request, and take the generated IOS XE configuration into NetBrain Change Agent for a What-If analysis. The job renders configuration on localhost. It sends no commands to network devices.

The lab simulates a policy generated from an incomplete service inventory. The proposed delta permits the new customer prefix and removes Client 2's existing exact permit from both upstream export paths. Client 1's entries are left in place. The access port and new subnet are valid inputs to this scenario.

## Configure the ATC baseline

The ATC workstation subnets are Client 1 on `172.31.2.0/24` and Client 2 on `172.31.4.0/24`. In an existing AAP project, merge these two values into the populated `vars/atc_lab.yml`. For a new project, complete the remaining fields from the live lab. The attachment and BGP values in `examples/lab-baseline.yml`, including prefix-list names and sequence numbers, are illustrative.

| Setting | What to enter |
|---|---|
| `attachment` | Verified available routed service port, device name as shown in NetBrain, and IS-IS process. |
| `client_1_prefix`, `client_2_prefix` | The distinct, canonical IPv4 prefixes currently advertised for the two clients. Use the advertised network and mask, even if the client IPs are recorded separately. |
| `origins` | Devices originating the new prefix into BGP. For each, set its AS, existing `network` route-map, the route-map's matching prefix-list, and a free sequence for the new permit. The template uses the lab's global IPv4 `network` syntax. |
| `exports` | Both devices that advertise the existing client routes toward the chosen source. For each, set the existing outbound prefix-list, the sequence of Client 2's exact permit, and a free sequence for the new permit. Use the export sequence if a device shares the same list for origin and export. |

Before the demo, pick one source upstream of the two export points that currently reaches both clients. Verify that each export path advertises Client 2 through the named policy, that no later permit or route-map clause would still export it, and that an aggregate or alternate path would not preserve reachability. Verify that Client 1 has a separate surviving permit. Choose a new service prefix unused in the lab and sequence numbers that precede any terminal deny. The generator checks the two client prefixes for overlap. Other IP allocations and live policy behavior are checked in the lab and during What-If.

## Configure AAP

1. Add the project files to the ATC AAP Project source repository and sync the Project. Keep the playbook, `vars/`, `filter_plugins/`, and `templates/` at the same level. Use an execution environment with ansible-core and Python 3.
2. Create an **ATC - New Customer Service** job template. Select the project, an inventory with only `localhost`, type **Run**, and `provision_customer_service.yml`. The job needs no machine credentials. Leave **Variables → Prompt on launch** unset.
3. Enable the four required survey questions below. `survey_spec.json` contains the equivalent payload for the controller job template's `survey_spec/` endpoint. Set defaults for the verified service subnet and attachment in AAP if you want a guided launch.

| Question | Variable | Input |
|---|---|---|
| Service name | `service_name` | Text, 1–48 characters |
| Customer subnet (CIDR) | `customer_prefix` | Unused canonical IPv4 /24 |
| Attachment device | `attachment_device` | Device name matching `vars/atc_lab.yml` |
| Attachment interface | `attachment_interface` | Full interface name matching `vars/atc_lab.yml` |

## Retrieve the proposed configuration

Launch the job and open its output. The **Show the proposed configuration in the job output** task contains the text. To extract a clean `.txt` file from the job artifact on AAP 2.5+, set `ATC_AAP_URL` to the gateway URL, `ATC_JOB_ID` to the completed job ID and `ATC_AAP_TOKEN` to an authorized token.

```bash
set -o pipefail
curl -fsS --oauth2-bearer "$ATC_AAP_TOKEN" \
  "${ATC_AAP_URL%/}/api/controller/v2/jobs/${ATC_JOB_ID}/" |
  jq -er '.artifacts.proposed_change_text | strings | select(length > 0)' \
  > ATC-Proposed-Change.txt
```

Use the file when the command succeeds. On standalone controller or AWX, the job path is `/api/v2/jobs/<id>/`.

## Hand off to NetBrain

Attach the output and give Change Agent the verified upstream source and both workstation IPs. Use a Client 1 IP in `172.31.2.0/24` and a Client 2 IP in `172.31.4.0/24`.

> Run a pre-change What-If analysis on the attached candidate. From [source IP], both [Client 1 IP] and [Client 2 IP] are currently reachable. Check whether both paths would remain reachable and whether the new service prefix would be advertised. Inspect the BGP export policy on both upstream paths and check for alternate or covering routes. Identify any affected existing service and provide the evidence and your Go/No-Go recommendation. Do not execute the change.

Expect a No-Go if the proposal removes the active permits for `172.31.4.0/24` on both upstream paths and no alternate or covering route preserves reachability. Client 1 on `172.31.2.0/24` serves as the control.

## Try the generator locally

```bash
ansible-playbook -i inventory.yml provision_customer_service.yml \
  -e @examples/lab-baseline.yml -e @examples/new-service.yml
```

`examples/ATC-Proposed-Change.txt` is the output from those illustrative inputs. Use the configured live baseline to generate a candidate for the real What-If session.

[Red Hat job template and survey documentation](https://docs.redhat.com/en/documentation/red_hat_ansible_automation_platform/2.5/html/using_automation_execution/controller-job-templates) · [Cisco IOS XE BGP prefix-list commands](https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/iproute_bgp/command/iproute_bgp-xe-3se-3650-cr-book/iproute_bgp-xe-3se-3850-cr-book_chapter_01.pdf#page=36)
