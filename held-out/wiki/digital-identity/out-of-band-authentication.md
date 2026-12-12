# Out-of-Band Authentication

> Sources: NIST SP 800-63B Revision 3, 2020-03-02; NIST SP 800-63B-4, July 2025
> Raw: [Rev. 3 authenticators](../../raw/digital-identity/2020-03-02-sp-800-63b-rev3-authenticators.md); [Rev. 4 authenticators](../../raw/digital-identity/sp-800-63b-rev4-authenticators.md); [Rev. 4 change log](../../raw/digital-identity/sp-800-63b-rev4-changelog.md)
> Updated: 2026-12-12

## Overview

Out-of-band authentication proves that someone holds a particular device, usually a phone, by using a second communication channel. A code sent by text message is the best-known example. It counts as something you have. NIST allows it but restricts the use of the telephone network, and it does not resist phishing.

## How It Works

The service creates a short-lived random secret, and the user carries it between two channels:

1. The service sends the secret to the device, and the user types it into the sign-in page.
2. The sign-in page shows the secret, and the user passes it to the device, for example by scanning a QR code.

> **Status: Disputed**
> Revision 3 allows a third method: the same secret appears on both channels, and the user compares them and approves. Revision 4 no longer accepts it, because users approve requests without comparing. In "authentication fatigue" attacks, an attacker sends many requests until the user approves one to make them stop.

## Rules for the Secret

- It is valid for at most 10 minutes and accepted only once.
- Revision 3 asks for at least 20 bits of entropy; Revision 4 asks for at least six decimal digits or the equivalent.
- If it is shorter than 64 bits, the number of failed attempts must be limited. In Revision 4, requesting a new secret does not reset the count.

## Which Channels Are Allowed

Email is not allowed in either revision. Revision 4 explains why: a mailbox may be protected only by a password, and messages can be intercepted or rerouted. Codes that confirm an email address or recover an account are a different matter and may be sent by email.

> **Status: Disputed**
> Revision 3 forbids voice-over-IP (VoIP) numbers along with email, since they do not prove possession of a specific device. Revision 4 removes the prohibition on VoIP phone numbers.

## The Telephone Network

Use of the public switched telephone network, for text messages or voice calls, is restricted in both revisions. Services should look for warning signs first, such as a swapped device, a changed SIM or a ported number. Changing the registered phone number counts as binding a new authenticator. Revision 4 adds that every user must be offered an alternative, because some live in areas with poor coverage.

## Multi-Factor Version

Revision 4 recognizes multi-factor out-of-band authenticators, which need a password or biometric before each use. One of these is enough for AAL2 on its own.

## See Also

- [Authentication Assurance Levels](authentication-assurance-levels.md)
- [Account Recovery](account-recovery.md)
