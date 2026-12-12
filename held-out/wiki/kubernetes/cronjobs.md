# CronJobs

> Sources: Kubernetes documentation v1.21, 2021-03-26; Kubernetes documentation v1.36, 2026-05-13; Kubernetes blog, 2021-04-09
> Raw: [CronJob, v1.21 docs](../../raw/kubernetes/2021-03-26-cron-jobs-v1-21.md); [CronJob, v1.36 docs](../../raw/kubernetes/2026-05-13-cron-jobs-v1-36.md); [CronJob reaches GA](../../raw/kubernetes/2021-04-09-blog-cronjob-reaches-ga.md)
> Updated: 2026-12-12

## Overview

A CronJob creates Jobs on a repeating schedule, like one line of a crontab file. Typical uses are backups and reports. It became generally available in Kubernetes v1.21, together with a new, faster controller. Because a run can occasionally be skipped or started twice, the Jobs should be idempotent.

## Schedule

The schedule has five fields: minute, hour, day of the month, month and day of the week. For example, `0 3 * * 1` runs weekly on a Monday at 3 AM. Macros such as `@hourly` and `@daily` also work.

> **Status: Disputed**
> The v1.21 documentation says all schedule times are based on the time zone of the kube-controller-manager. The v1.36 documentation says that applies only when no time zone is given: the `.spec.timeZone` field sets one for each CronJob, and is stable as of v1.27.

Putting `TZ` or `CRON_TZ` inside the schedule is not supported and causes a validation error in v1.36.

## Naming

A CronJob name can have at most 52 characters. The controller appends 11 characters, and a Job name is limited to 63.

## When Runs Overlap

`.spec.concurrencyPolicy` decides what happens if the previous Job is still running:

| Policy | Effect |
| --- | --- |
| `Allow` (default) | both run at the same time |
| `Forbid` | the new run is skipped |
| `Replace` | the new run replaces the old one |

The policy applies only to Jobs created by the same CronJob.

## Missed Runs

`.spec.startingDeadlineSeconds` sets how late a Job may still start. Without it there is no deadline. A value below 10 seconds may prevent the Job from being scheduled at all, because the controller checks every 10 seconds.

If more than 100 schedules were missed since the last scheduled time, the controller does not start the Job and logs an error. With a deadline set, it counts only the runs missed within that period. So after a long outage, a CronJob that runs every minute recovers if its deadline is 200 seconds, but not if the deadline is unset.

Setting `.spec.suspend` to true stops future runs but leaves running Jobs alone. Suspended runs count as missed, and without a deadline they are scheduled immediately when the CronJob resumes.

## History

By default, a CronJob keeps 3 successful Jobs and 1 failed Job. Setting a limit to `0` keeps none of that kind.

## The New Controller

The original controller fetched every CronJob every 10 seconds and went through them one by one, which could overload the API server. Version 2 appeared as an alpha feature in v1.20 and became the default in v1.21. It uses a queue that wakes up when a CronJob is due, and can process CronJobs in parallel.

In a test with 5120 CronJobs, the old controller needed approximately 9 minutes to create 20 Jobs. The new one created them without any delay, even with 6120.

## See Also

- [Cleaning Up Finished Jobs](cleaning-up-finished-jobs.md)
- [Release Cadence and Support](release-cadence-and-support.md)
