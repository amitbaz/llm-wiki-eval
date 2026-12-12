# Ephemeral Containers

> Sources: Kubernetes documentation v1.21, 2021-02-09; Kubernetes documentation v1.36, 2024-01-19
> Raw: [Ephemeral Containers, v1.21 docs](../../raw/kubernetes/2021-02-09-ephemeral-containers-v1-21.md); [Ephemeral Containers, v1.36 docs](../../raw/kubernetes/2024-01-19-ephemeral-containers-v1-36.md)
> Updated: 2026-12-12

## Overview

An ephemeral container is a temporary container added to a Pod that is already running. It exists for troubleshooting, not for building applications. It is the only kind of container that can be added after a Pod has been created.

## When to Use One

`kubectl exec` is often enough to look inside a container. It fails in two cases: the container has crashed, or its image has no debugging tools. Distroless images are an example of the second. They leave out even a shell, which makes them smaller and safer but hard to inspect.

Sharing the process namespace helps, because the ephemeral container can then see the processes of the other containers.

## Limits

- It is never restarted automatically, and has no guaranteed resources.
- It cannot have ports, so `ports`, `livenessProbe` and `readinessProbe` are not allowed.
- Setting `resources` is not allowed.
- Once added, it cannot be changed or removed.
- It is not supported on static Pods, according to the v1.36 documentation.

## Creating One

Ephemeral containers are created through a special `ephemeralcontainers` handler in the API, not by editing the Pod specification. `kubectl edit` therefore cannot add one. The v1.21 documentation recommends `kubectl debug` rather than calling the API directly. After that, `kubectl attach`, `kubectl exec` and `kubectl logs` work as with any other container.

## Maturity

> **Status: Disputed**
> The v1.21 documentation warns that ephemeral containers are in early alpha, are not suitable for production clusters and could be removed entirely. It requires the `EphemeralContainers` feature gate. The v1.36 documentation carries no such warning and mentions no feature gate.

## See Also

- [Init and Sidecar Containers](init-and-sidecar-containers.md)
- [Container Lifecycle Hooks](container-lifecycle-hooks.md)
