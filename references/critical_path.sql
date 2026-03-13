-- Critical path on a startup window.
-- Requires sched_switch + sched_waking in the trace.
-- This uses an internal stdlib function which may not exist in all builds.

INCLUDE PERFETTO MODULE sched.thread_executing_span;
INCLUDE PERFETTO MODULE slices.flat_slices;

-- Resolve main thread utid for the target process.
SELECT
  t.utid
FROM thread t
JOIN process p ON p.upid = t.upid
WHERE p.name = 'com.example.app'
  AND t.name = 'main'
LIMIT 1;

-- Compute critical path for a specific window (startup ts..ts_end).
-- Replace <utid>, <start_ts>, <end_ts>.
SELECT *
FROM _thread_executing_span_critical_path(<utid>, <start_ts>, <end_ts>);

-- Aggregate blocked time by blocking process/thread and reason.
WITH cp AS (
  SELECT *
  FROM _thread_executing_span_critical_path(<utid>, <start_ts>, <end_ts>)
)
SELECT
  p.name AS blocking_process,
  t.name AS blocking_thread,
  cp.critical_path_blocked_state,
  cp.critical_path_blocked_function,
  SUM(cp.critical_path_blocked_dur) / 1e6 AS blocked_ms
FROM cp
JOIN thread t ON t.utid = cp.critical_path_utid
JOIN process p ON p.upid = t.upid
WHERE cp.critical_path_blocked_dur IS NOT NULL
GROUP BY
  blocking_process,
  blocking_thread,
  cp.critical_path_blocked_state,
  cp.critical_path_blocked_function
ORDER BY blocked_ms DESC;
