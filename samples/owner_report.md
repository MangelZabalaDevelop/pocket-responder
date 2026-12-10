# What happened (case CASE-20261208-043629)

**Severity:** Critical

**What you told us:** "Maya from Ruta says: last night a black window flashed on the support laptop, and now it is really slow. I am scared someone got in. Can you find out what happened and tell me what to do?"

## In short

An intruder first got into the support laptop on 2 May 2020 at 02:55 UTC. They set up a way to come back automatically on the support laptop and the developers' computer. They ran hidden commands on the support laptop. Other suspicious activity was seen on the support laptop. They tried to hide their tracks or switch off protection on the support laptop. They stole saved passwords on the support laptop and the developers' computer. Using that access they moved on to the developers' computer. They gathered files on the developers' computer to take them away.

![The attack in 5 stages](story_map.png)

## The attack in 5 stages

1. **Initial access: How did they get in?** Disguised program opened (The support laptop, 02:55 UTC).
2. **Enumeration: What did they map and reach?** Reached 1 more computer (The developers' computer).
3. **Extraction: What did they steal?** Saved passwords (The support laptop and the developers' computer).
4. **Exfiltration: What left the network?** Data sent outside (The developers' computer).
5. **Encryption: Did they lock or destroy data?** No encryption or damage seen.

## The story, step by step

1. **2020-05-02 02:55 UTC, the support laptop, got in.** A hidden program disguised as a screen saver was opened on the support laptop. This is the moment the black window you saw appeared, and it is where the attack began.
2. **2020-05-02 02:58 UTC, the support laptop, set up a way back in.** The intruder quietly gained higher-level control on the support laptop, which let them run hidden programs without the usual pop-up warnings.
3. **2020-05-02 02:58 UTC, the support laptop, ran hidden commands.** A hidden program was pulled out of a picture file that was sitting in the Downloads folder, and it was run quietly in the background. This is how the real attack code got onto the laptop.
4. **2020-05-02 03:00 UTC, the support laptop, other suspicious activity.** A password-copying tool was placed on the support laptop, ready to be used to steal the passwords stored in memory.
5. **2020-05-02 03:02 UTC, the support laptop, hid its tracks.** The intruder wiped the traces of how they got in, deleting the initial disguised program and the tooling they had placed on the support laptop.
6. **2020-05-02 03:04 UTC, the support laptop, set up a way back in.** A hidden program was installed on the support laptop that starts automatically every time the machine boots, so the intruder can keep coming back even after a restart.
7. **2020-05-02 03:04 UTC, the support laptop, set up a way back in.** A shortcut was placed in the laptop's start-up folder, so the hidden program also runs every time a user signs in. This is a second way the intruder keeps coming back.
8. **2020-05-02 03:05 UTC, the support laptop, stole passwords.** The passwords and logins stored in the laptop's memory were copied by the intruder. Any account that was logged in at that moment is now at risk.
9. **2020-05-02 03:06 UTC, the support laptop, stole passwords.** A program that watches the keyboard was started on the support laptop, so anything typed after that moment (including passwords) could be captured.
10. **2020-05-02 03:09 UTC, the developers' computer, spread to other computers.** From the support laptop, the intruder reached into the developers' computer and started running commands there, using a remote-connection channel that is normally used for administration.
11. **2020-05-02 03:09 UTC, the developers' computer, stole passwords.** The passwords and logins stored in the developers' computer were also copied, using the same remote channel. This is the second time the intruder copied passwords.
12. **2020-05-02 03:11 UTC, the developers' computer, set up a way back in.** A hidden helper service was installed on the developers' computer, using a stolen login. This service is what lets the disguised program run on that machine. The password for that account was seen in plain text during this step.
13. **2020-05-02 03:16 UTC, the developers' computer, gathered your files.** Files that belong to Maria were gathered into a password-protected archive on the developers' computer, and at the same moment a hidden program was sending data out of the network. The archive was not seen being sent, but the data channel was active.
14. **2020-05-02 03:19 UTC, the support laptop, ran hidden commands.** The hidden program that was installed on the support laptop is still running. It quietly starts a common system helper to hide itself, which is one reason the laptop feels slow.
15. **2020-05-02 03:21 UTC, the support laptop, set up a way back in.** The start-up shortcut that was placed on the support laptop fired again, running a hidden program that loads its code into memory without touching the disk. This is the second wave of the attack on the laptop.
16. **2020-05-02 03:21 UTC, the support laptop, hid its tracks.** The laptop's built-in antivirus was turned off, so it can no longer warn you about new threats. This is why the laptop is still at risk.

## What we recommend now (needs your approval)

- **Disconnect the support laptop from the network.** The support laptop has a hidden program that keeps running, its antivirus is off, and it is the source of the attack on the other computer. *(status: awaiting owner approval)*
- **Disconnect the developers' computer from the network.** The developers' computer was reached from the support laptop, and files belonging to Maria were gathered and sent out of the network from it. *(status: awaiting owner approval)*
- **Lock the account "pbeesly".** The password for Maria's account was stolen and used to reach the developers' computer, so it should be turned off until a new password is set. *(status: awaiting owner approval)*

## Your recovery checklist

1. **Change passwords from a clean device.** Use your phone or a computer that was not affected. Change every password that was used on the affected computers: email first, then banking, then everything else. Turn on two-step verification.
2. **Have the affected computers wiped and reinstalled.** The intruder left a way to come back. Removing single files is not enough: a professional should reinstall them. The evidence is already sealed, so this can start as soon as you approve.
3. **Check every computer, not only the one that showed the problem.** The intruder moved between computers. Treat every computer marked as affected in this report the same way.
4. **Ask your insurer or a lawyer about the files that were gathered.** Depending on what those files contain (customer or staff data), you may have to tell customers or the authorities. This report and the sealed package are the proof they will ask for.
5. **Turn your security protection back on.** Make sure Windows security (Defender) is on and up to date on every computer after cleaning.
6. **Tell your bank if banking was used on these computers.** They can watch for unusual payments while passwords are being changed.
7. **Keep this report and the sealed evidence package.** Your insurer, IT provider or the police may ask for them. The package's fingerprint (SHA-256) proves it has not been changed.

Every statement above is backed by evidence listed in the technician report.