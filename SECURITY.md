# Security

## Threat model

`fsg` is a local judgment tool. It reads a JSON report and runs the probes the
operator names. The operator is trusted with their own machine. This tool does not
defend against a malicious report: a report can lie about effects, and an effect
can be a command the operator chose.

## Practices

- Standard library only; no dependencies to supply or patch.
- No network calls, no telemetry, no credentials, no writes outside the report path given.
- `effect` executes an argument vector without a shell, so shell metacharacters in
  arguments are not interpreted. The operator is still choosing what to execute.
- Report paths are opened as given; there is no implicit directory traversal or expansion.
- Exit codes are the contract: 0 pass, 1 fail, 3 unverified, 4 usage/IO error. A crash that
  returns something else is a bug; please report it with the exact command and input.

## Reporting

Open an issue with the command, the input and the observed exit code. Please do not
post tokens or private data; redact them.