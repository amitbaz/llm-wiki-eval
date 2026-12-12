# Cleaning Up Finished Jobs

> Sources: Kubernetes documentation v1.21, 2021-02-26; Kubernetes documentation v1.36, 2024-10-14; Kubernetes documentation v1.36, 2026-05-13
> Raw: [TTL controller, v1.21 docs](../../raw/kubernetes/2021-02-26-ttlafterfinished-v1-21.md); [Automatic cleanup, v1.36 docs](../../raw/kubernetes/2024-10-14-ttlafterfinished-v1-36.md); [CronJob, v1.36 docs](../../raw/kubernetes/2026-05-13-cron-jobs-v1-36.md)
> Updated: 2026-12-12

## Overview

A finished Job stays in the Kubernetes API so that you can see whether it succeeded. Kubernetes can delete it automatically after a set time, called its TTL (time to live). CronJobs have their own limits on how many finished Jobs they keep.

## Setting a TTL

Set `.spec.ttlSecondsAfterFinished` on the Job. The timer starts when the Job's status changes to `Complete` or `Failed`. Once it expires, the controller deletes the Job and everything that depends on it, such as its Pods. Finalizers are still honored.

The field can be set at several moments:

- in the manifest, before the Job runs
- on a Job that has already finished
- by a mutating admission webhook, when the Job is created or when it finishes

The webhook lets administrators enforce one policy for the whole cluster, or keep failed Jobs longer than successful ones. The v1.36 documentation also suggests writing your own controller for Jobs that match a selector.

## Status of the Feature

> **Status: Outdated** (2026-12-12)
> The v1.21 documentation describes the feature as beta, enabled by default, and says it can be disabled with the `TTLAfterFinished` feature gate. The v1.36 page no longer mentions a beta stage or a feature gate.

> **Status: Disputed**
> The v1.21 documentation says the controller handles only Jobs for now and may be expanded to other resources, such as Pods and custom resources. The v1.36 documentation says it is only supported for Jobs and mentions no such plan.

## Things to Watch

- **Extending too late:** if the TTL has already expired, a longer one may not save the Job, even if the API accepts the change.
- **Clock differences:** the controller compares timestamps, so clocks that disagree can cause Jobs to be deleted at the wrong time. The v1.21 documentation says NTP is required on all nodes to avoid this. The v1.36 documentation only warns about the risk.

## Limits on CronJobs

A CronJob keeps the 3 most recent successful Jobs and 1 failed Job by default. The fields are `.spec.successfulJobsHistoryLimit` and `.spec.failedJobsHistoryLimit`. This cleans up by count, while the TTL cleans up by age.

## See Also

- [CronJobs](cronjobs.md)
