# Authentication Assurance Levels

> Sources: NIST SP 800-63B Revision 3, 2020-03-02; NIST SP 800-63B-4, July 2025
> Raw: [Rev. 3 assurance levels](../../raw/digital-identity/2020-03-02-sp-800-63b-rev3-aal.md); [Rev. 4 assurance levels](../../raw/digital-identity/sp-800-63b-rev4-aal.md); [Rev. 4 change log](../../raw/digital-identity/sp-800-63b-rev4-changelog.md)
> Updated: 2026-12-12

## Overview

NIST defines three authentication assurance levels (AALs). A higher level gives more confidence that the person signing in controls the authenticators bound to the account. AAL1 allows a single factor, AAL2 requires two, and AAL3 also requires a cryptographic key that resists phishing.

## The Three Levels

| | AAL1 | AAL2 | AAL3 |
| --- | --- | --- | --- |
| Confidence | some (Rev. 3), basic (Rev. 4) | high | very high |
| Factors | one or more | two | two |
| Replay resistance | not required | required | required |
| Authentication intent | not required | recommended | required |

Federal agencies must choose at least AAL2 when personal information is made available online.

## What Can Be Used

**AAL1** accepts any authenticator type, including a password alone. Revision 4 adds that services should offer multi-factor options even here.

**AAL2** needs either one multi-factor authenticator or two separate factors, one of them something you have. In Revision 3 the other factor must be a password. Revision 4 also accepts a biometric comparison. Unlocking a phone does not count as a factor in Revision 3, because the service cannot know how it was unlocked.

**AAL3** is stricter:

> **Status: Disputed**
> Revision 3 requires a hardware-based authenticator at AAL3, and lists six combinations, some of which include one-time password devices. Revision 4 requires a cryptographic authenticator with a non-exportable private key instead, and allows only two combinations: multi-factor cryptographic authentication, or single-factor cryptographic authentication with a password or biometric comparison.

Because synced passkeys can be exported, they cannot be used at AAL3.

## Phishing Resistance

Revision 3 calls this verifier impersonation resistance and requires it only at AAL3. Revision 4 also requires services to offer at least one phishing-resistant option at AAL2. Federal agencies must require their staff, contractors and partners to use it.

## Validation

> **Status: Disputed**
> For AAL3, Revision 3 requires multi-factor authenticators validated at FIPS 140 Level 2 or higher overall, with Level 3 physical security. Revision 4 reduces this to Level 1 or higher overall.

## Security Controls

> **Status: Disputed**
> Revision 3 ties the security controls to the level: the low baseline of SP 800-53 at AAL1, the moderate baseline at AAL2 and the high baseline at AAL3. Revision 4 asks for the moderate baseline at every level.

How long a session may last also depends on the level: see [Session Management](session-management.md).

## See Also

- [Password Requirements](passwords.md)
- [Session Management](session-management.md)
- [Syncable Authenticators](syncable-authenticators.md)
- [Biometrics](biometrics.md)
