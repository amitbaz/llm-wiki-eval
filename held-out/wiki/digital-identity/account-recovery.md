# Account Recovery

> Sources: NIST SP 800-63B Revision 3, 2020-03-02; NIST SP 800-63B-4, July 2025
> Raw: [Rev. 3 lifecycle](../../raw/digital-identity/2020-03-02-sp-800-63b-rev3-lifecycle.md); [Rev. 4 events](../../raw/digital-identity/sp-800-63b-rev4-events.md); [Rev. 4 change log](../../raw/digital-identity/sp-800-63b-rev4-changelog.md)
> Updated: 2026-12-12

## Overview

Account recovery restores access for someone who has lost the authenticators they need. It is an attractive target for attackers, so NIST sets rules for how it is done and requires that the user be notified. The best protection is to avoid it by registering more than one authenticator.

## Backup Authenticators

Both revisions encourage users to have at least two ways to authenticate, such as a one-time password app and a printed list of codes. Revision 3 says a service should permit additional authenticators. Revision 4 says it must.

> **Status: Disputed**
> When an authenticator is added, Revision 3 says the service should notify the user. Revision 4 says it shall, by a means independent of the transaction.

## When Everything Is Lost

> **Status: Disputed**
> In Revision 3, a user whose identity was proofed at IAL2 or IAL3 and who loses all authenticators of a factor must repeat identity proofing, possibly in a shorter form. In Revision 4, recovery at AAL2 is possible without repeating it: with two recovery codes obtained by different methods, or with one code plus a single-factor authenticator that is still bound to the account.

## Recovery Methods in Revision 4

| Method | How it works |
| --- | --- |
| Saved recovery code | issued at enrollment, at least 64 bits, kept offline by the user and replaced after use |
| Issued recovery code | sent to an address on file when needed, at least six decimal digits |
| Recovery contact | a code sent to a trusted person, who passes it on |
| Repeated identity proofing | for accounts that were proofed before |

An issued code is valid for a limited time:

- 10 minutes by text message or voice
- 24 hours by email
- 21 days by post within the contiguous United States, and 30 days elsewhere

Codes sent to a recovery contact may be valid for 24 hours longer.

> **Status: Disputed**
> For codes sent by post, Revision 3 allows a maximum of 7 days, or up to 21 days by exception for addresses that the U.S. Postal Service does not reach directly. Revision 4 allows 21 days, or 30 days outside the contiguous United States.

Accounts proofed at IAL3 that can authenticate at AAL3 also need a biometric comparison with the sample taken during the original in-person proofing.

## Forgotten Passwords

Forgetting a password is common, and a backup password would be forgotten too. In Revision 4, replacing a forgotten password while another authenticator still works is not account recovery, but the binding of a new authenticator.

## Lost and Stolen Authenticators

A lost authenticator should be treated as stolen. Even a damaged one counts as compromised, because its secret might be extracted. Users need only one factor to report a loss. A suspended authenticator can be reactivated after the user signs in with another valid one.

## Notifications

Revision 4 requires services to support at least two notification addresses for each account. A notification must explain what to do if the user did not cause the event.

## See Also

- [Password Requirements](passwords.md)
- [Out-of-Band Authentication](out-of-band-authentication.md)
