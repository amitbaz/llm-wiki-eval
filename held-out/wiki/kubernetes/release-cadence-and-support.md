# Release Cadence and Support

> Sources: Kubernetes blog, 2020-08-31; Kubernetes blog, 2021-07-20
> Raw: [Increasing the Kubernetes Support Window to One Year](../../raw/kubernetes/2020-08-31-blog-increase-kubernetes-support-one-year.md); [Kubernetes Release Cadence Change](../../raw/kubernetes/2021-07-20-blog-kubernetes-release-cadence.md)
> Updated: 2026-12-12

## Overview

Kubernetes changed its release policy twice in two years. From version 1.19, each minor release is supported for one year instead of 9 months. From 2021, there are three releases a year instead of four. Both changes give users more time to upgrade.

## Longer Support

For many years a new minor release came out every 3 months, and the three newest were supported, which gave each about 9 months. A survey in early 2019 showed that a significant share of users did not upgrade within that time. The answers suggested that 12-14 months would help them stay on supported versions. A year also fits annual planning.

Versions 1.16, 1.17 and 1.18 stayed under the old rule. They still received close to a year of support, because the 1.19 release was delayed by the events of 2020. Version 1.19 came out on the 26th of August 2020, 11 months after 1.16.

## Fewer Releases

> **Status: Outdated** (2026-12-12)
> The 2020 post describes a new minor release every 3 months. In April 2021 the project moved from four releases a year to three.

The change was merged on April 23, 2021 and applied from the 1.22 release. The new policy says:

- A release cycle takes approximately 15 weeks.
- The first release of the year starts in the second or third week of January.
- The last one is finished by the middle of December.
- There is a break of at least two weeks between cycles.

## Why

The 1.19 cycle was much longer than usual because of the COVID-19 pandemic, and 2020 ended with three releases. The number of enhancements in each cycle had also been growing, and with it the work for contributors and for companies that build on Kubernetes.

## Effects

- A feature needs at least 12 months to go from alpha to stable, up from 9.
- Each release contains more changes to review before upgrading.
- Users spend less time on upgrades, and contributors have more time for planning and testing.

The policy is not a formal long-term support (LTS) policy.

## See Also

- [Dockershim Removal](dockershim-removal.md)
- [CronJobs](cronjobs.md)
