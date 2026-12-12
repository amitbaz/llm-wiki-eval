# Syncable Authenticators

> Sources: NIST SP 800-63B-4, July 2025; NIST SP 800-63B Revision 3, 2020-03-02
> Raw: [Rev. 4 syncable authenticators](../../raw/digital-identity/sp-800-63b-rev4-syncable.md); [Rev. 4 assurance levels](../../raw/digital-identity/sp-800-63b-rev4-aal.md); [Rev. 4 authenticators](../../raw/digital-identity/sp-800-63b-rev4-authenticators.md); [Rev. 3 authenticators](../../raw/digital-identity/2020-03-02-sp-800-63b-rev3-authenticators.md)
> Updated: 2026-12-12

## Overview

A syncable authenticator can copy its secret key to cloud storage, called a sync fabric, and from there to the user's other devices. This makes it hard to lose access. NIST added rules for such authenticators in Revision 4. They are accepted up to AAL2, but not at AAL3, because AAL3 requires keys that cannot be exported.

## A Change of Position

> **Status: Disputed**
> For one-time password authenticators, Revision 3 says they should discourage and shall not facilitate copying the secret key onto multiple devices. Revision 4 lets a user export the key to a sync fabric and retrieve it with a new device.

## Requirements

- Keys in the sync fabric must be stored encrypted, with a security strength of at least 112 bits.
- Access to the sync fabric must be protected by multi-factor authentication equivalent to AAL2.
- The private key must be used only on the local device.
- The user should be able to see which services have a synced key, but never the key itself.

Federal staff face additional rules. The sync fabric must meet FISMA moderate protections or the equivalent, and managed devices must prevent syncing to unauthorized devices.

## WebAuthn Flags

Many syncable authenticators build on the W3C's WebAuthn specification. Its flags tell a service what happened:

| Flag | Meaning | Guidance |
| --- | --- | --- |
| User Present | the user touched or otherwise interacted with the authenticator | should be confirmed |
| User Verified | the device checked the user locally | must be inspected; if not set, treat as single-factor |
| Backup Eligible | the key can be synced | may be used to restrict use |
| Backup State | the key has been synced | public-facing applications should not base acceptance on it |

## Meeting AAL2

- **Phishing resistance:** each key pair works only with the website for which it was created.
- **Replay resistance:** every transaction includes a random nonce.
- **Two factors:** the user unlocks the key with a PIN or biometric.

## Sharing

Some providers let users share keys with other people. Organizations can prevent this on managed devices. For public services there is no similar control, so agencies should assume that any syncable authenticator may be shared. The risk is not new, since passwords and one-time passwords can be shared as well.

Attestation, by which a device proves its make and capabilities, gives more certainty. Its absence should not block public use, because that could push people to weaker methods such as text messages.

## See Also

- [Authentication Assurance Levels](authentication-assurance-levels.md)
- [Biometrics](biometrics.md)
