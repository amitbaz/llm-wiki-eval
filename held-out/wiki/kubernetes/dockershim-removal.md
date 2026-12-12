# Dockershim Removal

> Sources: Kubernetes blog, 2020-12-02; Kubernetes blog, 2022-02-17; Kubernetes blog, 2022-05-03
> Raw: [Don't Panic: Kubernetes and Docker](../../raw/kubernetes/2020-12-02-blog-dont-panic-kubernetes-and-docker.md); [Updated: Dockershim Removal FAQ](../../raw/kubernetes/2022-02-17-blog-updated-dockershim-faq.md); [Dockershim: The Historical Context](../../raw/kubernetes/2022-05-03-blog-dockershim-historical-context.md)
> Updated: 2026-12-12

## Overview

Dockershim was a piece of code inside Kubernetes that let it run containers with Docker Engine. It was deprecated in v1.20 and removed in v1.24. Images built with Docker still work, but clusters now need a container runtime that implements the Container Runtime Interface (CRI), such as containerd or CRI-O.

## Why Dockershim Existed

At first Kubernetes supported only Docker Engine. When users wanted other runtimes, the project created the CRI as a common interface. Docker Engine is older than the CRI and does not implement it, so dockershim filled the gap. It was meant to be temporary.

## Why It Was Removed

- Maintaining it had become a heavy burden, and it made the kubelet more complex.
- Newer features, such as cgroups v2 and user namespaces, were largely incompatible with it.
- Docker adds conveniences for people, which Kubernetes does not need. What it needs is containerd, which is one part of Docker.

## When It Was Removed

> **Status: Disputed**
> The December 2020 post says in one place that removal was planned for the 1.22 release in late 2021, a date that was later struck out, and in another that it would come as early as v1.23. The 2022 posts say it happened in v1.24.

## What Still Works

- Images from `docker build` run on every CRI runtime, because they follow the Open Container Initiative (OCI) standard. Private images work as well.
- Docker can still be used on a developer's own computer.
- Docker Engine itself can still be used as a runtime through `cri-dockerd`, an adapter maintained by Mirantis and Docker.

## What Can Break

- Anything that uses the Docker socket, `/var/run/docker.sock`. Building images inside the cluster is the common case; kaniko, img and buildah are alternatives.
- Scripts on the nodes that call `docker`.
- Custom `dockerd` settings, which must be carried over to the new runtime.
- Logging configuration, and monitoring or security agents that expect Docker.

A kubectl plugin, Detector for Docker Socket, finds workloads that mount the socket.

## The Reaction

The announcement in 2020 caused panic, partly because people took it to mean the end of Docker. The project later said that it should have communicated more clearly.

## See Also

- [Pod Security](pod-security.md)
- [Release Cadence and Support](release-cadence-and-support.md)
