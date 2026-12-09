# The test lab

We built a pretend small-business office as five virtual machines so that Pocket Responder can be tested on a
business network that behaves like a real one, without touching anybody's real computers. Every person, file,
invoice and order in it is fake.

The lab was set up for the first draft of this project's story, a bakery called Rosa's Bakery. The README's story
now follows Maya and Ruta, but the lab kept its original setup, so the domain name, the accounts, the folders and the
web store below still belong to that bakery. They are fixed in the machines, and changing them would mean rebuilding
the lab. When Pocket Responder talks to the owner it uses the organization name and the computer labels in
[`config/scope.live.yaml`](../config/scope.live.yaml), not these names.

![Test lab: five virtual machines on a VMware host, the router and the Dell Pro Precision with GB10 on the lab network](img/lab_network.png)

**Status, December 2026.** The lab is built and verified, and live mode is connected to it: the Pocket Responder
client runs on the four Windows machines, and on December 4 one collection from each sealed 61 event log files (about
396,000 events) with every fingerprint matching the one taken on the machine. There is no intrusion in the lab yet.
The investigation in the main README, its samples and its numbers come from replay mode: the public recording of
MITRE's APT29 emulation ([Safety and scope](../README.md#safety-and-scope)).

## Host and network

- **One VMware Workstation host,** a separate PC with an Intel Core i9-14900K (24 cores, 32 threads) and 128 GB of
  RAM. The lab needs x86 Windows machines, and the GB10 is an Arm system kept for Pocket Responder.
- **Bridged networking.** Every virtual machine sits on the lab LAN, `192.168.0.0/24`, next to the GB10
  (`192.168.0.8`).
- **The router** (`192.168.0.1`) gives the machines internet access for updates and the clock. No port is forwarded
  from the internet to any of them.

| Machine | Address | System | Role |
|---|---|---|---|
| `DC01` | 192.168.0.12 | Windows Server 2022 | Domain controller and DNS for `rosasbakery.local` |
| `CASHIER-PC` | 192.168.0.11 | Windows 11 | Maria's computer at the counter, where a break-in would most likely start |
| `FS01` | 192.168.0.14 | Windows 11 | File server: `\\FS01\Shared` |
| `SQL01` | 192.168.0.18 | Windows 11 | Billing database on SQL Server 2022 Developer |
| `WEB01` | 192.168.0.64 | Ubuntu Server 24.04 | Online orders store: Nginx, Flask and PostgreSQL |

## The domain and its people

All accounts belong to invented people.

| Account | Who | Groups |
|---|---|---|
| `rosa` | Rosa, the owner | Domain Admins, GG-Sales, GG-Accounting |
| `maria` | Maria, the cashier | GG-Sales |
| `carlos` | Carlos, the baker | GG-Production |
| `andrew` | Andrew, the external accountant | GG-Accounting |
| `it.admin` | The IT technician who set up the network | Domain Admins |
| `svc_sql` | The account SQL Server runs under | Domain Users |

| Group policy | What it does |
|---|---|
| `LAB-Audit` | Advanced audit policy: logons, Kerberos, account changes, process creation with the full command line, file shares, policy changes. Large event logs |
| `LAB-PowerShell` | PowerShell script block logging, module logging and transcripts |
| `LAB-RemoteAdmin` | WinRM, SMB, RPC, remote event log and RDP, allowed only from the GB10, the lab machines and the VMware host |
| `LAB-DriveMaps` | Drive `Z:` to `\\FS01\Shared` for the three work groups |

## The data, all generated with Faker

- **FS01:** Accounting, Orders, Recipes, Photos and Payroll folders with about 400 documents, permissions by group
  (Maria can write to Orders and is denied Payroll) and a daily shadow copy.
- **SQL01:** the `Billing` database with 800 customers, 60 products, 6,000 invoices and 18,026 invoice lines, backed
  up every day.
- **WEB01:** "Rosa's Bakery · Online Orders", a catalog, an order form and an admin panel, with 1,502 orders in
  PostgreSQL.
- **A normal workday.** Scheduled tasks run as Maria on CASHIER-PC every 20 to 40 minutes during business hours: they
  save files to the Orders folder, read invoices from SQL01 and open the web store, so the logs look like a business
  at work.

## What the machines record

| Machine | Evidence |
|---|---|
| All four Windows machines | Sysmon with the sysmon-modular configuration, process creation with the full command line (4688), logons (4624), PowerShell script blocks (4104) |
| DC01 | Kerberos service tickets (4769) and account changes |
| FS01 and SQL01 | Shared-file access (5140, 5145) |
| WEB01 | auditd with the Neo23x0 rules, Nginx and sign-in logs |

When the lab was finished (December 3, 2026) a verification script confirmed, machine by machine, that Sysmon was
running and each of these events was being written, that every Windows machine was authenticated to the domain, and
that their clocks agreed within 3 milliseconds.

## Weak spots, on purpose

A lab with perfect security would teach nothing about a small business, so the lab has the usual gaps:

- The owner's everyday account is a domain admin.
- The three Windows 11 machines share one local administrator account and password, because nobody set up LAPS.

## What is not there

- No attack, exploit or threat-simulation tools.
- No real personal data.
- Nothing reachable from the internet.
- Defender, the firewall, UAC and auditing stay on.
- Nothing on WEB01 from Pocket Responder: this build collects Windows event logs only. The four Windows machines run
  the Pocket Responder client ([what live mode needs](../README.md#live-mode-what-to-install-and-how-to-give-access)).

## Next

1. ~~Wire live collection~~: done on December 4, 2026.
2. Emulate an intrusion on these machines only, with a written manifest of every step as the answer key.
3. Run the crew on it and publish the resulting evidence and the manifest, never the tools used to produce them.
