# Init and Sidecar Containers

> Sources: Kubernetes documentation v1.21, 2021-07-28; Kubernetes blog, 2023-08-25; Kubernetes documentation v1.36, 2024-09-18; Kubernetes documentation v1.36, 2026-01-18
> Raw: [Init Containers, v1.21 docs](../../raw/kubernetes/2021-07-28-init-containers-v1-21.md); [Native sidecar containers](../../raw/kubernetes/2023-08-25-blog-native-sidecar-containers.md); [Init Containers, v1.36 docs](../../raw/kubernetes/2024-09-18-init-containers-v1-36.md); [Sidecar Containers, v1.36 docs](../../raw/kubernetes/2026-01-18-sidecar-containers-v1-36.md)
> Updated: 2026-12-12

## Overview

Init containers run before the application containers in a Pod and must finish first. Sidecar containers start before the application too, but keep running beside it. Kubernetes implements a sidecar as a special kind of init container, with `restartPolicy: Always`.

## Init Containers

Init containers run one at a time, in the order listed. Each must succeed before the next one starts. If one fails, it is retried, unless the Pod's `restartPolicy` is Never; then the whole Pod fails.

They are useful to:

- wait for a Service to exist
- run setup tools that should not be in the application image
- read Secrets that the application must not see

Because they may run more than once, their code should be idempotent. Regular init containers do not support probes or lifecycle hooks.

> **Status: Disputed**
> The v1.21 documentation says that altering an init container's image field is equivalent to restarting the Pod. The v1.36 documentation says it does not restart the Pod or trigger its recreation.

## Sidecar Containers

Sidecars are used for logging, monitoring, network proxies and data synchronization. The concept was described in 2015, but for years there was no native support. Users had two imperfect options: an init container, which had to exit before the application could start, or a second application container, which had no defined start order and could keep a Pod from terminating.

Native sidecars solve both problems:

- They start in order, before the application.
- They are restarted if they exit.
- They do not stop a Job from completing.
- Unlike regular init containers, they support probes.

The next container starts once the sidecar has started, or once its startup probe succeeds if it has one.

> **Status: Outdated** (2026-12-12)
> The 2023 blog post introduces native sidecars as an alpha feature in Kubernetes 1.28 and recommends them only for short-lived testing clusters. According to the v1.36 documentation, the feature has been active by default since v1.29.

## Shutdown Order

When a Pod terminates, the sidecars wait until the application container has fully stopped. They are then shut down in the opposite order of their appearance in the specification. If the application uses up the whole grace period, the sidecars are killed before they can finish cleanly. Nonzero exit codes from sidecars are therefore normal and can be ignored.

## Resources

For init containers, the highest single request counts, since they run one after another. Application containers and sidecars run together, so their requests are added up. The Pod's effective request is the higher of the two results, plus any Pod overhead. An init container can therefore reserve more than the Pod needs later.

## See Also

- [Container Lifecycle Hooks](container-lifecycle-hooks.md)
- [Ephemeral Containers](ephemeral-containers.md)
- [In-Place Pod Resize](in-place-pod-resize.md)
