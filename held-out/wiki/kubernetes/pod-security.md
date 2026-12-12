# Pod Security

> Sources: Kubernetes blog, 2021-04-06; Kubernetes documentation v1.36, 2024-03-19
> Raw: [PodSecurityPolicy Deprecation: Past, Present, and Future](../../raw/kubernetes/2021-04-06-blog-podsecuritypolicy-past-present-and-future.md); [Pod Security Admission, v1.36 docs](../../raw/kubernetes/2024-03-19-pod-security-admission-v1-36.md)
> Updated: 2026-12-12

## Overview

Role-based access control decides who may create a Pod, but not what the Pod may contain. A Pod can be a simple web server or a privileged command prompt with full access to the node. Admission control closes this gap. Kubernetes first did this with PodSecurityPolicy (PSP), and now does it with the simpler Pod Security admission controller.

## PodSecurityPolicy

PSP was built in from Kubernetes 1.3. An administrator wrote policies and used access rules to decide which policy applied to which Pod. It had serious usability problems:

- It was easy to grant broader permissions than intended, and hard to see which policy applied.
- It could change a Pod's settings, but not in a predictable way.
- It had no dry run or audit mode, so adding it to an existing cluster was risky.

It was deprecated in Kubernetes 1.21 and removed in v1.25. PodSecurityContext, which has a similar name, is a part of the Pod specification and was not affected.

> **Status: Outdated** (2026-12-12)
> When PSP was deprecated in April 2021, its successor was a prototype with the temporary name "PSP Replacement Policy", aimed at an alpha release in Kubernetes 1.22. It is now the built-in Pod Security admission controller.

## Pod Security Admission

The current controller enforces three predefined levels from the Pod Security Standards: `privileged`, `baseline` and `restricted`. They are set for each namespace with labels, separately for three modes:

| Mode | When a Pod breaks the policy |
| --- | --- |
| `enforce` | the Pod is rejected |
| `audit` | a note is added to the audit log |
| `warn` | the user sees a warning |

A namespace can use different levels for different modes, for example enforcing one level while warning about a stricter one. A label can also pin the policy to a particular Kubernetes version.

The `audit` and `warn` modes also check objects that create Pods, such as Deployments. The `enforce` mode checks only the Pods themselves.

## Exemptions

Administrators can exempt usernames, runtime classes and namespaces. Exempting a controller's service account is dangerous: anyone who can create a Deployment would then bypass the policy.

## Choosing a Tool

The built-in controller is simple on purpose. Clusters with complex rules are better served by external admission controllers. The 2021 post names K-Rail, Kyverno and OPA/Gatekeeper.

## See Also

- [Dockershim Removal](dockershim-removal.md)
- [Release Cadence and Support](release-cadence-and-support.md)
