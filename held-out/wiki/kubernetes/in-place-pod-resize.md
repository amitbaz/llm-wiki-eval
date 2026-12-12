# In-Place Pod Resize

> Sources: Kubernetes blog, 2023-05-12; Kubernetes blog, 2025-05-16; Kubernetes blog, 2025-12-19
> Raw: [In-place Resource Resize, alpha](../../raw/kubernetes/2023-05-12-blog-in-place-pod-resize.md); [In-Place Pod Resize, beta](../../raw/kubernetes/2025-05-16-blog-in-place-pod-resize-beta.md); [In-Place Pod Resize, stable](../../raw/kubernetes/2025-12-19-blog-ippr-goes-ga.md)
> Updated: 2026-12-12

## Overview

In-place Pod resize changes the CPU and memory of a running Pod, often without restarting its containers. Before, a change meant recreating the Pod. The feature was alpha in Kubernetes v1.27, beta in v1.33 and became stable in 1.35, more than 6 years after it was first conceived.

## How It Works

- `spec.containers[*].resources` holds the desired resources.
- `status.containerStatuses[*].resources` holds the actual resources of the running container.

Tools that read the Pod specification to learn what a container really has must read the status instead.

> **Status: Disputed**
> The 2023 post says resources can be changed simply by patching the running Pod's specification. The 2025 posts say changes must go through the separate `resize` subresource, for example with `kubectl edit pod <pod-name> --subresource resize`.

## Following a Resize

> **Status: Disputed**
> In the alpha version, a `resize` field in the Pod's status showed `Proposed`, `InProgress`, `Deferred` or `Infeasible`. The beta version deprecates that field and reports two Pod conditions instead: `PodResizePending` and `PodResizeInProgress`.

A deferred resize is one that the node cannot grant yet, and tries again later. An infeasible one can never fit on the node. In the stable version, deferred resizes are retried by PriorityClass first, then by QoS class, then by how long they have waited.

## Shrinking Memory

> **Status: Disputed**
> The beta post from May 2025 lists decreasing memory limits as something not yet allowed. The stable post from December 2025 says the restriction has been lifted.

The kubelet shrinks memory only if current use is below the new limit, to avoid the container being killed for lack of memory. The check is not a guarantee.

## Uses

- Java applications that need much more CPU while starting than afterwards
- game servers whose number of players changes
- development environments that are idle until a build starts
- databases and other stateful services, for which a restart is costly

The Vertical Pod Autoscaler can use the feature through its `InPlaceOrRecreate` mode, which tries a resize first and recreates the Pod only if needed. This mode has reached beta.

## Remaining Limits

- Only CPU and memory can be resized.
- It cannot be combined with swap, the static CPU Manager or the static Memory Manager.
- Java and Python runtimes cannot change their memory without a restart.

## See Also

- [Init and Sidecar Containers](init-and-sidecar-containers.md)
