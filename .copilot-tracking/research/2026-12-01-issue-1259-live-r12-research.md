# Issue 1259 live r12 research (2026-12-01)

Research disposition: executed. Planning Readiness: Ready.

* Issue #1259 criteria 1 to 3 are ticked; 4 and 5 are open. Runs r10 and r11 already cover regular file, dangling link, ancestors, loops, race and unsearchable parent.
* Gap found by a real-filesystem probe (verify, schedule, publish on a synthetic signed registry): an existing archive directory with mode 0 is untested. Behaviour is correct: verify and schedule give `problem`, due null; publish gives `refused archive_unreadable`.
* Mode 0o500 (readable, not writable) is a distinct storage-capacity case, out of scope.
* Smallest change: one `unlistable_directory` scenario in `UnusableArchivePathTests.scenarios`, skipped for root.
* Azure: apps are image-based, no ranking publication job; not applicable. No credential used.
