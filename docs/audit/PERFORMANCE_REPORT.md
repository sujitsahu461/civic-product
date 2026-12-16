# Performance measurements

| Lab measure | Baseline | Candidate |
|---|---:|---:|
| Dashboard summary queries | 10 | 1 |
| Serialized complaint list queries | 12 | 3 |
| Web entry JavaScript | 354.01 kB | 356.37 kB |
| Gzipped entry | 114.65 kB | 115.50 kB |
| Landing logo source | 952,373 bytes PNG | 106,170 bytes WebP |

The query comparison used CaptureQueriesContext against the same SQLite fixture with five synthetic complaints and a super admin. It measures statements, not time. Existing regression tests enforce the candidate query budgets. The scoped officer lookup can add queries. The candidate has 47 generated JavaScript files totaling 1,197,637 bytes. Routes are lazy loaded. The entry grew. The smaller brand mark is already used by the background. Asset size difference must not be interpreted as measured network savings. The hero JPEG is still 1,093,864 bytes and has a priority hint and dimensions.

- [ ] NOT VERIFIED. No field p75 LCP, INP, CLS, Lighthouse, slow network profile, CDN compression or production latency data. Capture representative traffic with privacy review. Compare p75 targets of 2.5 seconds LCP, 200 ms INP and 0.1 CLS separately from lab medians. Measure cold starts and database contention.
