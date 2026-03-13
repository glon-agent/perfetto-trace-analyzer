---
name: perfetto-trace-analyzer
description: Analyze Perfetto traces (.perfetto-trace/.trace/.pftrace) for Android app startup latency and jank. Use when you need to identify Android App Startups intervals (from user click to startup complete), break down a target app main process into stage durations with reasons, and trace critical-path blockers across processes/threads to explain slow or janky behavior.
---

# Perfetto Trace Analyzer

## Overview

Use Perfetto trace processor SQL plus Android startup modules to extract startup windows, stage breakdowns, and critical-path blockers, then summarize the root causes of slow starts or jank with clear timestamps and visuals.

## Quick Start

- Inputs: trace file path, target package/process name, optional `startup_id` or time window tied to user feedback.
- Tools: Perfetto trace processor (`trace_processor_shell`) or Python `perfetto.trace_processor`.
- Critical path requires `sched_switch` + `sched_waking` events. If absent, fall back to `thread_state` blockers.

## Workflow

### 1. Identify App Startup Interval(s)

- Use [references/startup.sql](references/startup.sql) to list Android App Startups for a package.
- Pick the startup window that matches the user report (closest timestamp or the slowest `dur`).
- Interpret `ts..ts_end` as click-to-startup-complete. Use `android_startup_time_to_display` for TTID.

### 2. Break Down Main Process Stages

- Use [references/startup_breakdowns.sql](references/startup_breakdowns.sql) for opinionated breakdowns.
- Summarize by `reason` to report stage durations; use the detailed rows for a timeline.
- If you need main-thread slices, join to `slice` and filter `thread.name = 'main'`.

### 3. Critical Path and Blockers

- Try [references/critical_path.sql](references/critical_path.sql) to compute critical path on the startup window.
- Aggregate blocked time by blocking process/thread and `critical_path_blocked_state/function`.
- If the critical path function is unavailable, use [references/fallback_blockers.sql](references/fallback_blockers.sql) to attribute blockers via `thread_state` and `waker_utid`.

### 4. Visualize

- For summary bars (reason → duration), export `reason,dur_ms` CSV and run [scripts/render_svg_bars.py](scripts/render_svg_bars.py).
- For timeline visualization, export `label,start_ms,dur_ms` CSV and run [scripts/render_mermaid_gantt.py](scripts/render_mermaid_gantt.py).

### 5. Report Template

Produce a concise report with:
- Startup window(s): `startup_id`, `ts`, `ts_end`, `dur`, `startup_type`, TTID.
- Stage breakdown: top reasons with durations and percentages.
- Critical path blockers: process/thread, blocked state/function, total blocked ms.
- Diagnosis: 1–3 likely root causes mapped to timepoints and blocking evidence.

## Notes

- Always include explicit timestamps (ns or ms) when correlating with user-reported lag.
- If multiple startups exist, justify which one you analyzed.
