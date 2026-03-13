-- Opinionated startup breakdowns (stage-level reasons).
-- Requires PerfettoSQL stdlib module.

INCLUDE PERFETTO MODULE android.startup.startup_breakdowns;

-- Summary by reason for a startup_id.
SELECT
  reason,
  SUM(dur) / 1e6 AS dur_ms,
  COUNT(*) AS intervals
FROM android_startup_opinionated_breakdown
WHERE startup_id = 1
GROUP BY reason
ORDER BY dur_ms DESC;

-- Timeline rows (use for a Gantt/timeline chart).
SELECT
  ts,
  dur,
  reason,
  slice_id,
  thread_state_id
FROM android_startup_opinionated_breakdown
WHERE startup_id = 1
ORDER BY ts;
