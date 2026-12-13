# cloudflare-tunnel tunnel rollout and forward recovery

Applies to PR #459. Keep its operational merge hold until Gate accepts the route baseline and this procedure. Source checks are not live acceptance.

## Preconditions

Use existing direct Kubernetes API access, independent of the public tunnel, and verify `kubectl --request-timeout=15s get --raw=/readyz` returns `ok`. Record current connector names, image, `/ready` connection counts and intended routes. Never print credentials or arbitrary origin responses. Preserve the tunnel ID, credential Secret, mounted configuration and remote routes. The shared tunnel's repository route mirror is not authoritative; never replace remote routes from it.

Confirm capacity for one extra connector (25m CPU/32Mi requests, 100m CPU/128Mi limits). Resolve or explicitly disposition pre-existing origin failures before acceptance. Ginger needs authenticated application acceptance; shared routes need authenticated MCP acceptance and disposition of the absent content origin. A public 403 is not application acceptance.

## Rollout

Gate merges only after current-head review/CI and operational acceptance prerequisites. Flux performs the change; no imperative apply or restart. Roll one tunnel at a time. maxUnavailable=0/maxSurge=1 retains existing availability until a replacement passes `/ready` twice and remains ready for 30 seconds. Startup gets up to 300 seconds. Timings are conservative budgets, not measured startup percentiles.

Read new-pod `/ready` through the direct API (substitute an observed pod name):

```sh
kubectl --request-timeout=15s get --raw=/api/v1/namespaces/cloudflare-tunnel/pods/POD:2000/proxy/ready
kubectl -n cloudflare-tunnel get deployment cloudflared
```

Require connected status, stable registrations, unchanged remote/local route configuration and authenticated intended-route acceptance. Baseline on December 12 was four connections per connector. Deployment Ready alone does not validate the application.

## Failed rollout / recovery

Leave old serving replicas intact. A 600-second progress deadline reports failure; it does not roll back automatically. Use the independent API to inspect targeted new-pod events, sanitized logs and `/ready`. Submit a reviewed forward-fix Git commit; reconcile once if needed after approval. Do not rollout-undo, delete healthy connectors, reset tunnel credentials, change DNS or overwrite remote ingress.

If every connector fails, the direct API remains the management path; repair forward through Git and confirm both connector and authenticated route recovery. No induced outage has been rehearsed. Loss of the LAN/API itself is a separate failure class.

The existing connection-dependent `/ready` liveness probe is unchanged: shared upstream failure can still restart connectors. Startup failures restart the new pod after its budget. Readiness gating protects rollout availability, not established session continuity or shared upstream failure. Do not invent a process-local health endpoint; evaluate liveness separately.
