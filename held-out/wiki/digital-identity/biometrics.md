# Biometrics

> Sources: NIST SP 800-63B Revision 3, 2020-03-02; NIST SP 800-63B-4, July 2025
> Raw: [Rev. 3 authenticators](../../raw/digital-identity/2020-03-02-sp-800-63b-rev3-authenticators.md); [Rev. 4 authenticators](../../raw/digital-identity/sp-800-63b-rev4-authenticators.md); [Rev. 4 change log](../../raw/digital-identity/sp-800-63b-rev4-changelog.md)
> Updated: 2026-12-12

## Overview

A biometric recognizes a person by a characteristic such as a fingerprint or face. NIST supports only limited use of biometrics: they must be combined with a physical authenticator, and never stand alone. Revision 4 tightened the accuracy requirement and banned voice comparison.

## Why Use Is Limited

- A match is a matter of probability, while a password or key is either right or wrong.
- Biometrics are not secrets. A face can be photographed, and fingerprints can be lifted from objects.
- A stolen biometric is hard to revoke.
- Storing biometrics centrally raises privacy concerns.

Revision 4 also requires that users always have a non-biometric alternative.

## Accuracy

Two error rates matter. The false match rate (FMR) is the chance that an impostor is accepted. The false non-match rate (FNMR) is the chance that the right person is rejected.

> **Status: Disputed**
> Revision 3 requires an FMR of 1 in 1000 or better. Revision 4 requires one in 10000 or better, for all demographic groups, and recommends an FNMR of less than 5 %.

## Presentation Attacks

A presentation attack shows the sensor a fake, such as a photo. Presentation attack detection (PAD) tries to spot it.

> **Status: Disputed**
> In Revision 3, PAD is recommended for every kind of biometric and required for none. Revision 4 requires PAD for facial recognition and recommends it for iris and fingerprint.

Revision 3 recommends at least 90% resistance in testing. Revision 4 recommends that fewer than 0.07 of impostor attacks be accepted.

## Failed Attempts

Both revisions allow no more than five consecutive failures, or 10 when PAD is in place. In Revision 4 the system must then wait at least 30 seconds before each further attempt, up to 50 failures in total, or 100 with PAD. After that the biometric is disabled, and another factor is offered if one is available.

## Where the Comparison Happens

Comparison on the user's own device is preferred, because a central store is a target for attacks on many people at once. If comparison is central, the sensor must be authenticated and the data sent over a protected channel. Samples must be erased right after use.

In Revision 4, using a biometric to sign in must be a separate step from unlocking the phone, although the same finger or face may be used for both.

## See Also

- [Authentication Assurance Levels](authentication-assurance-levels.md)
- [Syncable Authenticators](syncable-authenticators.md)
