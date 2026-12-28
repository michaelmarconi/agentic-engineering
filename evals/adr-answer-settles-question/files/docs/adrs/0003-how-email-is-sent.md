---
# Change status only through the sdlc plugin's skills, which check each change; a change made by hand is not checked.
type: ADR
status: Draft 📝
date: 2026-10-20
---

# Send email through a queue

## Question

How should the web app send its emails, so a slow or failing email provider never slows down a request?

## Decision

Chosen: send email through a queue, a table in the app's own database, which requests add to and a
separate worker sends from. The person's request no longer waits on the provider, and a queued
email survives a restart. The worker retries a failed email for up to 24 hours, then marks it as
failed and alerts the team.

## Background

Welcome and invoice emails are sent while the web request waits. When the email
provider is slow, pages take up to 20 seconds to load. When it is down, the request fails and
the person sees an error even though their action succeeded.

## Options

| Option | Outcome | Why |
| --- | --- | --- |
| Send through a queue | Chosen | Requests never wait on the provider, and queued emails survive restarts |
| Send through a separate message broker | Rejected | We send about 200 emails a day, which a table handles, and a broker is another service to run |
| Send in the request | Rejected | A slow or failing provider slows or fails the person's request |
| Send in a background thread of the web process | Rejected | |

## Consequences

- Good: pages that send email load as fast as the rest.
- Good: a provider outage delays emails instead of failing requests.
- Bad: the worker is one more service to run and monitor.
- Bad: an email arrives late when the provider is down, by up to 24 hours, and never arrives if the
  provider is down for longer.
- Bad: an email is sometimes sent twice, when the worker stops after sending it and before
  recording that it was sent.

## Out of scope

None.

## How we'll check

Applies to: any code that sends an email.

1. Inspection shows request-handling code only adds emails to the queue.
2. Inspection shows only the worker calls the email provider.
3. Test: an email queued before the web process and the worker restart is still sent.
4. Test: an email the provider refuses at first is sent once the provider accepts it, and one it
   refuses for 24 hours is marked as failed and alerts the team.

## Open questions

### 1. Why a background thread was rejected

The ADR does not say why sending in a background thread of the web process was rejected.

> **Proposed:** Tell me what ruled it out.
>
> **Why:** Only you know the reason.

## Technical detail

None.
