# Deploy settings interpolated into shell commands: validate at save and at deploy (refined, 2026-10-19)

Security-scan intake (low). Refined to a spec.

- Pattern: project settings (a service name, a publish project path, a publish target path) were copied unchecked from a save
  endpoint into a deploy service that builds command lines by string interpolation (service stop, service query, publish, and a
  mirror copy to the target). The command runner took ONE argument string, so a safe argument list needs a signature change.
- Spec: allow only a strict service-name pattern, project files inside the project folder, and a target under an approved root.
- Validate at save AND at deploy start: stored values predate the fix, and sync jobs or direct file edits bypass the save endpoint.
- Out of scope, noted: who may call the save endpoint at all.
- Process: the description draft went over the length cap twice; capturing the generated body in a variable before the PUT blocked
  both before any write.
