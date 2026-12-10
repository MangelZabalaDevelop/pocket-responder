# Technical incident report (CASE-20261208-043629)

- Opened: 2026-12-08T04:36:29+00:00  ·  Mode: dataset  ·  Generated: 2026-12-08T05:04:27+00:00
- Events ingested: 196,081  ·  Sigma/Hayabusa detections: 43,971
- Journal hash chain intact: **True**

## Findings (chronological)

| ID | Time (UTC) | Host | Tactic | ATT&CK | Finding | Evidence |
|---|---|---|---|---|---|---|
| F-001 | 2020-05-02T02:55:57 | SCRANTON | Initial Access | T1204.002 | Patient zero: disguised .scr implant executed by explorer.exe under DMEVALS\pbeesly | E0022566, E0022619 |
| F-002 | 2020-05-02T02:58:32 | SCRANTON | Persistence / Privilege Escalation | T1548.002 | UAC bypass via DelegateExecute registry value | E0038001 |
| F-003 | 2020-05-02T02:58:44 | SCRANTON | Execution / Defense Evasion | T1027 | Steganographic stager: PowerShell decodes and IEXs payload hidden in monkey.png pixels | E0038420, E0038742 |
| F-004 | 2020-05-02T03:00:30 | SCRANTON | Other | T1588.002 | Credential-dump tooling (procdump) dropped to Downloads\SysinternalsSuite | E0112229, E0126935 |
| F-013 | 2020-05-02T03:02:06 | SCRANTON | Defense Evasion | T1070.004 | SDelete: patient-zero .scr, Draft.Zip, and SysinternalsSuite.zip securely overwritten on SCRANTON | E0005998, E0076381, E0076525 |
| F-007 | 2020-05-02T03:04:16 | SCRANTON | Persistence / Privilege Escalation | T1543.003 | CosmicDuke service 'javamtsup' installed as LocalSystem, auto-start | E0076964 |
| F-008 | 2020-05-02T03:04:24 | SCRANTON | Persistence / Privilege Escalation | T1547.001 | Startup persistence: hostui.lnk in Start Menu StartUp folder | E0077026 |
| F-005 | 2020-05-02T03:05:17 | SCRANTON | Credential Access | T1003.001 | In-memory credential dumping: PowerShell remote thread into lsass.exe | E0113452 |
| F-006 | 2020-05-02T03:06:59 | SCRANTON | Credential Access | T1056.001 | Empire Get-Keystrokes keylogger module loaded in PowerShell | E0034962, E0034966 |
| F-009 | 2020-05-02T03:09:24 | NASHUA | Lateral Movement | T1021.006 | Remote PowerShell sessions over WinRM from SCRANTON to NASHUA (10.0.1.4 → 10.0.1.6:5985) | E0056489, E0056519, E0056520, E0149146 |
| F-010 | 2020-05-02T03:09:31 | NASHUA | Credential Access | T1003.001 | Remote LSASS access on NASHUA via WinRM wsmprovhost.exe | E0153878 |
| F-011 | 2020-05-02T03:11:41 | NASHUA | Persistence / Privilege Escalation | T1543.003 | PSEXESVC helper service installed on NASHUA (4 rounds, first-time IPC$ access from 10.0.1.4) | E0155037, E0155065, E0155070, E0155072 |
| F-012 | 2020-05-02T03:16:19 | NASHUA | Collection / Exfiltration | T1041 | RAR with password: working.zip packed to Desktop (password Gzq5yKw); python.exe exfiltration channel to 192.168.0.4:8443 active at the same time | E0144419, E0139210, E0144656 |
| F-014 | 2020-05-02T03:19:35 | SCRANTON | Execution / Defense Evasion | T1218.011 | javamtsup.exe (CosmicDuke service) spawns sacrificial rundll32.exe with no parameters | E0045010, E0053361 |
| F-015 | 2020-05-02T03:21:31 | SCRANTON | Persistence / Privilege Escalation | T1055.001 | In-memory shellcode loader re-fired from hostui.lnk via HKLM\SOFTWARE\Javasoft 'value Supplement' (gzip+base64, VirtualAlloc/CreateThread) | E0079063, E0079230, E0046129 |
| F-016 | 2020-05-02T03:21:32 | SCRANTON | Defense Evasion | T1562.001 | Windows Defender real-time protection disabled via registry (DisableRealtimeMonitoring=1) | E0119793 |

## Indicators of compromise

| Type | Value | Evidence |
|---|---|---|
| account | `dmevals\pbeesly` | E0057269 |
| ip | `192.168.0.4` | E0139210 |
| process | `javamtsup` | E0076964 |
| file | `C:\ProgramData\Microsoft\Windows\Start Menu\Programs\StartUp\hostui.lnk` | E0077026 |
| file | `C:\ProgramData\victim\â€®cod.3aka3.scr` | E0022566 |
| file | `C:\Users\pbeesly\Desktop\working.zip` | E0144419 |

## Containment proposals

- P-001: `isolate_host` on `SCRANTON` (awaiting_owner_approval). SCRANTON is the initial-compromise host: CosmicDuke service (javamtsup) active, hostui.lnk startup persistence active, Defender disabled, in-memory shellcode loader re-fired. Isolate to stop lateral movement and further exfil.
- P-002: `isolate_host` on `NASHUA` (awaiting_owner_approval). NASHUA was laterally compromised via WinRM + PsExec; PSEXESVC service installed, working.zip packed and exfil channel to 192.168.0.4:8443 active. Isolate to stop any further exfil or movement.
- P-003: `disable_account` on `dmevals\pbeesly` (awaiting_owner_approval). DMEVALS\pbeesly's password (Fl0nk3rt0n!T0by) was captured in cleartext and used for PsExec lateral movement to NASHUA. Disable the account to cut off the attacker's access until the password is rotated and the machine is rebuilt.

## Evidence vault (chain of custody)

| Artifact | Host | Package | SHA-256 | Bytes | Collected |
|---|---|---|---|---|---|
| A001 | SCRANTON | logs | `a51b4e5fb258fcdf4725e5fce3a1d3194fe6c95c67dbfb2088e2c1ee546f435a` | 256,313,582 | 2026-12-08T04:36:39+00:00 |
| A002 | NASHUA | logs | `a2a54774a1e7f71163bfeb2d9413b87c9ddc6130906cbf35fc1e59527e0be2f2` | 59,996,833 | 2026-12-08T04:36:52+00:00 |
| A003 | NEWYORK | logs | `30a882c220c83abed18159a8d670a7132d2e7b23ef6db36ebe06a5ca3cdde62b` | 42,205,861 | 2026-12-08T04:36:59+00:00 |
| A004 | UTICA | logs | `69df26bf0d10f54769c657658f4a1676450f7859bcbe65a6ebe5b3a5d62dd733` | 26,817,753 | 2026-12-08T04:37:05+00:00 |

## Attack flow

```mermaid
flowchart LR
  S1["1. INITIAL ACCESS<br/><b>Disguised program opened</b><br/>The support laptop, 02:55 UTC<br/><i>steps 1, 3</i>"]:::hit
  S2["2. ENUMERATION<br/><b>Reached 1 more computer</b><br/>The developers' computer<br/><i>steps 10</i>"]:::hit
  S3["3. EXTRACTION<br/><b>Saved passwords</b><br/>The support laptop and the developers' computer<br/><i>steps 8, 9, 11</i>"]:::hit
  S4["4. EXFILTRATION<br/><b>Data sent outside</b><br/>The developers' computer<br/><i>steps 13</i>"]:::hit
  S5["5. ENCRYPTION<br/><b>No encryption or damage seen</b>"]:::miss
  S1 --> S2 --> S3 --> S4 --> S5
  H["STAYED HIDDEN<br/>2. Higher control gained<br/>4. Password-copying tool placed<br/>5. Traces wiped on laptop<br/>6. Hidden program installed<br/>7. Start-up shortcut added<br/>12. Hidden helper service installed"]:::hide
  S1 -.- H
  classDef hit fill:#D7263D,color:#ffffff,stroke:#000000,stroke-width:2px
  classDef miss fill:#F1F3F5,color:#868E96,stroke:#ADB5BD,stroke-dasharray:4 3
  classDef hide fill:#000000,color:#76B900,stroke:#76B900
```