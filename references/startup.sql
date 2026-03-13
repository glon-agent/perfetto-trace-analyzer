-- Android App Startups: locate startup windows and TTID.
-- Requires PerfettoSQL stdlib modules.

INCLUDE PERFETTO MODULE android.startup.startups;
INCLUDE PERFETTO MODULE android.startup.time_to_display;

-- List startups for a package.
-- Replace the package with the target app.
SELECT
  s.startup_id,
  s.ts,
  s.ts_end,
  s.dur,
  s.package,
  p.upid,
  p.pid,
  p.startup_type
FROM android_startups s
JOIN android_startup_processes p USING (startup_id)
WHERE s.package = 'com.example.app'
ORDER BY s.ts;

-- Time To Initial Display (TTID) for a given startup.
SELECT
  startup_id,
  time_to_initial_display AS ttid_dur,
  time_to_full_display AS ttfd_dur,
  ttid_frame_id,
  ttfd_frame_id,
  upid
FROM android_startup_time_to_display
WHERE startup_id = 1;
