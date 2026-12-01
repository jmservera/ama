# Details: issue 1258 live (2026-12-01)

Fault `os.fsync` on the directory whose inode equals `dirname(dirname(archive))`. Expect (409, committed_unconfirmed), no "/" in body error, one `ranking_snapshot_publication_unconfirmed` audit entry, one retained record that verifies, then 200 `written` False after the fault clears.
