-- Fallback blocker attribution using thread_state.
-- Use when critical path functions are unavailable.

-- Replace <main_utid>, <start_ts>, <end_ts>.
SELECT
  ts,
  dur,
  state,
  blocked_function,
  waker_utid
FROM thread_state
WHERE utid = <main_utid>
  AND ts BETWEEN <start_ts> AND <end_ts>
  AND state != 'Running'
ORDER BY ts;

-- Aggregate by waker process/thread and blocked reason.
SELECT
  p.name AS waker_process,
  t.name AS waker_thread,
  ts.state,
  ts.blocked_function,
  SUM(ts.dur) / 1e6 AS blocked_ms
FROM thread_state ts
LEFT JOIN thread t ON t.utid = ts.waker_utid
LEFT JOIN process p ON p.upid = t.upid
WHERE ts.utid = <main_utid>
  AND ts.ts BETWEEN <start_ts> AND <end_ts>
  AND ts.state != 'Running'
GROUP BY
  waker_process,
  waker_thread,
  ts.state,
  ts.blocked_function
ORDER BY blocked_ms DESC;
