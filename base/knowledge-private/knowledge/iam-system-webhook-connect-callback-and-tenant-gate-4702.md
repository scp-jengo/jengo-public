# Webhooks: SSRF guard at save + delivery + connect time, and the tenant gate

A pull request that restricted user-supplied webhook URLs (previously unrestricted, including internal addresses) and added a
tenant-scoped access check in place of a bare authenticated-user check with a client-supplied tenant id.

## Pattern worth reusing (any server-side fetch of a user-supplied URL)

- One pure classifier (IAM.Core/Security/PublicAddress): default-deny, IPv4 + IPv6, and IPv6 forms embedding IPv4
  (mapped, compatible, NAT64 64:ff9b::/96, 6to4 2002::/16) are judged on the embedded address. Uri normalises decimal/hex/short
  IPv4 hosts (2130706433, 0x7f000001, 127.1) to <ip-address> before the check, so test those forms.
- Three layers: save time (400), every delivery (re-resolve; covers old rows and changed DNS; record failed with NO body and
  do not retry), and the HttpClient SocketsHttpHandler.ConnectCallback that resolves itself and dials exactly the address it
  checked - the only layer without a DNS-rebinding window. AllowAutoRedirect=false and UseProxy=false (a proxy would be dialled
  instead of the target, bypassing the check).
- A host is refused if ANY resolved address is internal (mixed answers).
- Testing: fake IHostResolver + stub HttpMessageHandler for the delivery layer; real loopback TcpListener for the connect
  callback (refused -> listener.Pending() false; allowlisted host connects and a 302 comes back unfollowed).
- Optional Webhooks:AllowedHosts for local dev receivers (note appsettings already has an unrelated top-level AllowedHosts "*").

## Tenant gate

WebhookAccessResolver mirrors AuditAccessResolver (4714): SuperAdmin = all; else UserRoles rows (TenantAdmin/BuildingOwner/BuildingManager,
tenant-scoped, unexpired) narrowed by a tenant_id claim; service-account tokens none. Privilege check BEFORE the id lookup (403 for
unknown ids, no existence oracle). The tenant-admin set differs between sibling PRs (#146 audit and #148 webhooks use three roles;
#144/#147 use TenantAdmin only) - consolidate once they land.

## Gotchas

- Bash heredocs with an odd number of apostrophes inside C# comments break the whole tool call (nothing runs): use the Write tool for source files.
- WithWebHostBuilder(ConfigureTestServices) on IAMTestWebApplicationFactory shares the in-memory DB name, so seeding through the derived factory works and IHttpClientFactory can be stubbed to avoid real network calls.
- Existing subscriptions with internal URLs now fail at delivery; list them after deploy.
