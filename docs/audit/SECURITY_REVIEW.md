# Defensive security review

Scope is code, configuration, package advisories and isolated tests. [OWASP ASVS](https://asvs.owasp.org/) provides the review categories. No live intrusive testing or claim of ASVS certification.

| Control | Evidence and limit |
|---|---|
| Identity | Django password validators and default hashing, SimpleJWT refresh rotation and blacklist. Defaults are 15 minutes access and 7 days refresh. Logout uses /api/v1/auth/logout/. Existing access tokens may remain usable until expiry. Test settings use a fast hasher and disable throttles. |
| Role boundaries | Guest filing and public tracking use a locked account. Citizen records are owner scoped. Officer access follows department category or direct assignment. SUPER_ADMIN is the platform administrator. Explicit Django superuser remains privileged in permission classes. is_staff alone no longer grants API administration. Django admin model grants need separate review. |
| Authorization | apps/complaints/scoping.py, apps/accounts/permissions.py, civic_common/auth.py. ReleaseTests and TokenClaimTests exercise the staff-only denial. Verify existing staff role assignments and stale service claims on staging. |
| Privacy | 13 random characters for new reference suffixes, legacy lookup preserved. Public text omits description, location, resolution notes, remarks, evidence and feedback comments. Title, category, code, timestamps and status remain visible. Never treat tracking IDs as identity verification. |
| Session and recovery | Render defaults to a non-delivering mail backend. Dummy and console modes now report unavailable for everyone. Configured mail still returns a uniform acceptance response. Delivery, verification, MFA and recovery support require evidence. |
| Deployment | Production HTTPS redirect, secure session and CSRF cookies, HSTS, clickjacking policy, configured Vercel origin for CORS and CSRF. API responses are private and no-store. Signed media has a 900 second lifetime and an attachment fallback. Inspect live CDN behavior and expiration independently. |
| Abuse controls | DRF default rates are 1000/hour anonymous, 5000/hour authenticated and 120/minute auth. Verify proxy identity and multi-worker limits. Application throttling alone does not establish abuse resistance. |
| Browser | Web JWTs in localStorage, native secrets in SecureStore. Vercel config limits script origin, framing and object embeds. HTTPS image, media and connection sources remain broad for maps and hosted media. Verify all host policies before tightening. |
| Logging | Removed names, addresses, free text and identifiers from selected application log calls. Audit records still contain actor data. Review proxy paths, reset queries, signed media URLs, log sinks and retention. No claim of complete log sanitization. |

Django 6.0.10 returned seven advisories in the pinned backend scan. pip-audit 2.10.1 returned none for 6.0.11 and the remaining locked backend packages in that scan. npm audit reported root 2 moderate, web 1 high and 1 moderate, mobile 1 critical, 1 high, 6 moderate and 1 low initially. Final counts were root 2 moderate, web 0 and mobile 3 moderate. Remaining chains include minimatch via nodemon and Expo fingerprinting. No forced Expo downgrade. Recheck registries before release. Service-only unpinned transitive packages, repository history and host images require a separate review.

Recovery email templates escape HTML values. RecoveryContractTests verified acceptance at 3599 seconds and expiry at 3601 seconds in each application using in-memory delivery. SMTP credentials and delivery were not tested.
