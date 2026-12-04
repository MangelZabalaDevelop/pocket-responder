# What happened (case CASE-20261203-222027)

**Severity:** Critical

**What you told us:** "Something is wrong with our office computers. Last night a black window flashed on the front-office computer, then it got really slow, and now I am scared someone got in. I do not know anything about computers."

## In short

An intruder first got into the front-office computer on 2 May 2020 at 02:55 UTC. They set up a way to come back automatically on the front-office computer. They stole saved passwords on the front-office computer. Using that access they moved on to the second office computer. They gathered files on the second office computer to take them away. Other suspicious activity was seen on the front-office computer.

![The attack in 5 stages](story_map.png)

## The attack in 5 stages

1. **Initial access: How did they get in?** Hidden program started (The front-office computer, 02:55 UTC).
2. **Enumeration: What did they map and reach?** Reached 1 more computer (The second office computer).
3. **Extraction: What did they steal?** Passwords and business files (The front-office computer and the second office computer).
4. **Exfiltration: What left the network?** Files were packed, but no transfer was seen.
5. **Encryption: Did they lock or destroy data?** No encryption or damage seen.

## The story, step by step

1. **2020-05-02 02:55 UTC, the front-office computer, got in.** A hidden program in a folder named 'victim' was opened on the front-office computer. That is the black window you saw. From there, the intruder took control of the machine and started spreading.
2. **2020-05-02 02:58 UTC, the front-office computer, set up a way back in.** The intruder found a way to run programs with full admin rights without you seeing any warning. They also ran a hidden command that was hidden inside a picture file, so the computer did what they wanted without you noticing.
3. **2020-05-02 03:04 UTC, the front-office computer, set up a way back in.** The intruder left two ways to come back: a hidden program called javamtsup that starts automatically every time the computer boots, and a shortcut in the startup folder that runs their program at every login. Until these are removed, the front-office computer will keep giving them access even after a restart.
4. **2020-05-02 03:05 UTC, the front-office computer, stole passwords.** The intruder copied the passwords that Windows keeps for the user account pbeesly. With those passwords, the same person can log into other computers on your network without a password prompt. This is why you must change those passwords right away.
5. **2020-05-02 03:11 UTC, the second office computer, spread to other computers.** Using the copied passwords, the intruder logged into the second office computer from the front-office computer, copied its passwords too, and left a hidden remote-execution tool running on it. The second office computer is now also under their control.
6. **2020-05-02 03:16 UTC, the second office computer, gathered your files.** On the second office computer, the intruder packed stolen files into a password-protected archive called working.zip, then wiped the files and the tools they used with a secure-delete program. The logs do not show the archive leaving the network, but it was prepared to be taken out.
7. **2020-05-02 03:21 UTC, the front-office computer, other suspicious activity.** To avoid being noticed, the intruder used a trick to stop the security monitor from recording, and turned off Windows Defender's real-time protection on the front-office computer. From that point on, their activity would not be blocked or logged normally.

## What we recommend now (needs your approval)

- **Lock the account "pbeesly".** The password for the pbeesly account was copied by the intruder and was even seen in plain text when they used it to reach the second computer. Disabling this account stops anyone who has that password from logging in again. It can be re-enabled with a new password once the computers are clean. *(status: awaiting owner approval)*
- **Disconnect the front-office computer from the network.** The front-office computer is the one that was hacked. It has a hidden program that keeps starting by itself, and it is the source of the spread to the other computer. Taking it off the network stops it from doing more damage while we clean it. *(status: awaiting owner approval)*
- **Disconnect the second office computer from the network.** The second office computer was reached by the intruder using the copied passwords. It has a hidden remote-execution service and its files were packed into an archive that may have been taken out. Taking it off the network stops further access while we clean it. *(status: awaiting owner approval)*

## Your recovery checklist

1. **Change passwords from a clean device.** Use your phone or a computer that was not affected. Change every password that was used on the affected computers: email first, then banking, then everything else. Turn on two-step verification.
2. **Have the affected computers wiped and reinstalled.** The intruder left a way to come back. Removing single files is not enough: a professional should reinstall them. The evidence is already sealed, so this can start as soon as you approve.
3. **Check every computer, not only the one that showed the problem.** The intruder moved between computers. Treat every computer marked as affected in this report the same way.
4. **Ask your insurer or a lawyer about the files that were gathered.** Depending on what those files contain (customer or staff data), you may have to tell customers or the authorities. This report and the sealed package are the proof they will ask for.
5. **Tell your bank if banking was used on these computers.** They can watch for unusual payments while passwords are being changed.
6. **Keep this report and the sealed evidence package.** Your insurer, IT provider or the police may ask for them. The package's fingerprint (SHA-256) proves it has not been changed.

Every statement above is backed by evidence listed in the technician report.