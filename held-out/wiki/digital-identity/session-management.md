# Session Management

> Sources: NIST SP 800-63B Revision 3, 2020-03-02; NIST SP 800-63B-4, July 2025
> Raw: [Rev. 3 sessions](../../raw/digital-identity/2020-03-02-sp-800-63b-rev3-session.md); [Rev. 3 assurance levels](../../raw/digital-identity/2020-03-02-sp-800-63b-rev3-aal.md); [Rev. 4 sessions](../../raw/digital-identity/sp-800-63b-rev4-session.md); [Rev. 4 assurance levels](../../raw/digital-identity/sp-800-63b-rev4-aal.md)
> Updated: 2026-12-12

## Overview

A session lets a user keep working without signing in for every request. The user's software and the service share a session secret, often in a browser cookie. NIST limits how long a session may last, with stricter limits at higher assurance levels.

## Time Limits

Two timeouts apply. The overall timeout counts from the last authentication. The inactivity timeout counts from the last activity.

| Level | Revision 3 | Revision 4 |
| --- | --- | --- |
| AAL1 | 30 days | 30 days |
| AAL2 | 12 hours, or 30 minutes of inactivity | 24 hours, or 1 hour of inactivity |
| AAL3 | 12 hours, or 15 minutes of inactivity | 12 hours, or 15 minutes of inactivity |

> **Status: Disputed**
> At AAL2, Revision 3 requires users to authenticate again at least once per 12 hours and after 30 minutes of inactivity. Revision 4 recommends no more than 24 hours overall and no more than 1 hour of inactivity.

When a limit is reached, the session must end. The service may warn the user shortly before.

## Signing In Again

At AAL2, a user whose session is still within the overall limit can continue with only a password or a biometric, because the session secret serves as something you have. At AAL3, both factors are needed.

## The Session Secret

- The service creates it with an approved random generator, directly after authentication. It has at least 64 bits.
- It must be erased or invalidated when the user logs out.
- It should not be kept in HTML5 Local Storage, where cross-site scripting could expose it.
- After sign-in, the connection must not fall back from https to http.

> **Status: Disputed**
> Revision 3 says session secrets shall not survive a restart of the application or a reboot of the device. Revision 4 softens this to a recommendation for secrets used as bearer tokens, and lets secrets persist when the software proves possession cryptographically, as with device-bound session credentials.

## Cookies

Cookies must be limited to HTTPS and to as few hostnames and paths as practical. They should be hidden from JavaScript and expire around the end of the session. Revision 4 adds that a cookie should hold only an opaque string and must not contain readable personal information.

An access token, such as one from OAuth, does not show that the user is present. It may remain valid long after the session has ended.

## Monitoring

Revision 4 adds session monitoring, also called continuous authentication. The service may watch for changes in typing cadence, location, device or IP address, and then ask the user to authenticate again or end the session. Because this affects privacy, it must be part of the privacy risk assessment.

## See Also

- [Authentication Assurance Levels](authentication-assurance-levels.md)
