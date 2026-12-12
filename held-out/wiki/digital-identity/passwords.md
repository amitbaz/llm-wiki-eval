# Password Requirements

> Sources: NIST SP 800-63B Revision 3, 2020-03-02; NIST SP 800-63B-4, July 2025
> Raw: [Rev. 3 authenticators](../../raw/digital-identity/2020-03-02-sp-800-63b-rev3-authenticators.md); [Rev. 3 strength of memorized secrets](../../raw/digital-identity/2020-03-02-sp-800-63b-rev3-memorized.md); [Rev. 4 authenticators](../../raw/digital-identity/sp-800-63b-rev4-authenticators.md); [Rev. 4 strength of passwords](../../raw/digital-identity/sp-800-63b-rev4-passwords.md); [Rev. 4 change log](../../raw/digital-identity/sp-800-63b-rev4-changelog.md)
> Updated: 2026-12-12

## Overview

NIST's digital identity guidelines favor long passwords over complicated ones. They advise against composition rules and routine password changes, and rely instead on a minimum length, a blocklist, rate limiting and safe storage. Revision 3 called passwords "memorized secrets"; Revision 4 uses the everyday word. Revision 4 raised the minimum length and turned several recommendations into requirements.

## Length

Both revisions advise accepting passwords of up to at least 64 characters.

> **Status: Disputed**
> Revision 3 requires at least 8 characters for a password the user chooses, whatever it is used for. Revision 4 requires a minimum of 15 characters when the password is the only authentication factor, and allows eight only when it is part of multi-factor authentication.

Revision 3 also lets a service assign a random secret of only 6 characters, which may be all digits. The reasoning is that such a secret is hard to guess online as long as attempts are limited.

## Composition Rules

Composition rules demand a mix of character types. Users answer them predictably: someone who would have chosen "password" picks "Password1", or "Password1!" if a symbol is required. Breached password databases show that the rules help less than was once thought.

> **Status: Disputed**
> Revision 3 says verifiers should not impose composition rules, which leaves room for exceptions. Revision 4 says they shall not.

The same shift applies to periodic password changes: discouraged in Revision 3, forbidden in Revision 4. Both require a change when there is evidence of compromise.

## Blocklists

New passwords must be compared with a list of common, expected or compromised values, such as passwords from breaches, dictionary words and the name of the service. If there is a match, the user must be told why and choose another. Revision 4 compares the whole password, not parts of it, and warns that a very large list adds little security, because online guessing is already limited.

## Entering Passwords

- Revision 4 requires services to allow password managers and autofill. Revision 3 only recommended permitting "paste".
- Both recommend an option to display the password while it is typed.
- Hints that an unauthenticated person could see are forbidden, and so are prompts such as "What was the name of your first pet?"
- Passwords must not be truncated.

## Storage

Passwords must be salted and hashed with a deliberately slow function, so that a stolen file is expensive to crack. The salt must be at least 32 bits in length. Revision 3 mentions PBKDF2 with typically at least 10,000 iterations. Revision 4 gives no number and advises raising the cost over time. Both recommend an extra step with a secret known only to the verifier and stored separately.

## What Length Cannot Stop

Keystroke logging, phishing and social engineering work equally well against long and short passwords. Revision 4 states that passwords are not phishing-resistant.

## See Also

- [Authentication Assurance Levels](authentication-assurance-levels.md)
- [Account Recovery](account-recovery.md)
