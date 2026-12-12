# Container Lifecycle Hooks

> Sources: Kubernetes documentation v1.21, 2021-04-09; Kubernetes documentation v1.36, 2026-03-08
> Raw: [Container Lifecycle Hooks, v1.21 docs](../../raw/kubernetes/2021-04-09-container-lifecycle-hooks-v1-21.md); [Container Lifecycle Hooks, v1.36 docs](../../raw/kubernetes/2026-03-08-container-lifecycle-hooks-v1-36.md)
> Updated: 2026-12-12

## Overview

Lifecycle hooks let a container run code when it starts or is about to stop. `PostStart` runs right after the container is created, and `PreStop` runs before it is terminated. Hooks should be light, and must cope with being called more than once.

## The Hooks

**PostStart** runs at the same time as the container's main process. It may run before, during or after the main process starts, so it cannot be relied on for preparation. If it hangs, the container may not reach the `running` state.

**PreStop** runs before the container is terminated, for example after a failed liveness probe or during preemption. It must finish before the TERM signal is sent. It does not run if the container has already terminated.

If either hook fails, the container is killed.

## The Grace Period

The Pod's termination grace period starts before the `PreStop` hook and covers both the hook and the normal shutdown. Suppose `terminationGracePeriodSeconds` is 60, the hook takes 55 seconds and the container needs another 10 seconds to stop. The container is killed before it can stop normally.

## Handlers

> **Status: Disputed**
> The v1.21 documentation lists two types of handlers: Exec and HTTP. The v1.36 documentation lists three, adding Sleep, which pauses the container for a set time.

| Handler | What it does | Runs in |
| --- | --- | --- |
| Exec | runs a command, whose resources count against the container | the container |
| HTTP | sends a request to an endpoint on the container | the kubelet process |
| Sleep | waits | the kubelet process |

An HTTP handler rarely makes sense for `PostStart`, because the container's process may not be ready to answer.

## Custom Stop Signal

The v1.36 documentation adds a `StopSignal` setting. It defines the signal sent to stop the container, and overrides the `STOPSIGNAL` instruction in the image.

## Delivery

Hooks are delivered at least once. Usually that means exactly once, and a failed HTTP request is not sent again. In rare cases a hook runs twice, for instance when the kubelet restarts while sending it.

## Debugging

Hook logs do not appear in Pod events. A failure does: look for `FailedPostStartHook` or `FailedPreStopHook` with `kubectl describe pod`.

## See Also

- [Init and Sidecar Containers](init-and-sidecar-containers.md)
