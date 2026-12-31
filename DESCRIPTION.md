# false-success-guard

**About text:** Refuse to accept a success claim that no independent effect proves. Exit 0 with no effects is UNVERIFIED, a false effect FAILs, and an interrupted run never passes. Stdlib-only Python library and CLI.

**Description:** Verify that a run's success claim is backed by independent effects before trusting it. Stdlib-only Python library and CLI; UNVERIFIED when nothing is checked, FAIL when an effect is false.

**Topics:** false-success, verification, cli, python, stdlib, reliability, exit-codes, tooling

**Pain targeted:** A run reports success (exit 0, Ready, no error) while the work it was supposed to do never happened, and no one is told.