# Staff security engineer, design review

## Main concern
A credential that is valid, but accepted where it was never meant to work, while no log shows it. One consumer signing key from 2016 still worked in 2023, opened enterprise mail, and a customer noticed before the vendor did [1].

## How they really work
1. Sort by impact first. Snowflake threat models only risky work, and finds the risk before promising dates [10].
2. Draw components and data flows. Mark where privilege changes [9].
3. Write down unstated assumptions. Pair each boundary crossing with an actor [11].
4. Turn pairs into attack scenarios, then investigate the serious ones [11].
5. Choose in this order: redesign, standard control, custom control, accept the risk [9].
6. Compare the final diagram with the final code [9].

## Questions they always ask
Good and warning answers without a source are my conclusion.
- **Who issued this, for whom, and who checks it?** Good: the receiver ties key to issuer and checks audience and token type [13]. Warning: "the library validates it."
- **What happens with a valid token from the wrong tenant, issuer or service?** Good: a test shows rejection. Warning: only expired tokens tested.
- **If this key leaks, what opens, and for how long?** Good: named scope, tested revocation. Warning: "it cannot leave production."
- **Which log line shows misuse, and who sees it?** Good: a sample event and an alert owner. Warning: "we have audit logs."
- **What else uses the old path?** Good: a traffic list and removal date. Warning: "nobody uses it."
- **Who accepts what remains, until when?** Good: a named owner, a date, a trigger. Warning: "low risk" without a reason.

## How they check
- **Swap one field.** Mollema changed only the tenant ID in his own test tenants. The error said "identity not found", not "denied", which exposed nearly every Entra ID tenant [3].
- **Try to get in, with permission.** Datadog got real credentials from an unrelated repository. That was the proof [4].
- **Read the final policy, not its source.** One policy showed subject and audience checks. A duplicate Terraform key silently removed the subject check [4].
- **Do the attack, then look for its trace.** Okta missed downloads for 14 days, because another screen wrote a different event type [6].
- **Label the proof** (my conclusion): reproduced, traced in code or config, or assumed. Assumed means a test to run, not a blocker.

## Best practices
- **Reject by default on issuer, audience and type.** Holds when one issuer serves several receivers [13]. Fails if the signing key is stolen.
- **Put full validation in one shared library.** Holds when callers cannot skip checks. Fails when it checks only signatures and callers assume more [2].
- **Bind tokens to the sender.** Holds against stolen tokens. Fails when the attacker also gets the key or controls the client [14].
- **Rotate automatically and alert on key age** [1]. Holds when rollover is practiced. Microsoft stopped manual rotation after an outage [1].
- **Record issued tokens and check against the record.** Detects forged ones. Not possible for third parties using your identity provider [1].
- **Turn repeated findings into safe defaults** [10]. Holds for known patterns only.

## Anti-patterns
- **Signature valid means allowed.** Mail developers assumed the library checked issuer scope [2]. Early sign: no wrong-issuer test.
- **"Unused" credentials left alive.** Cloudflare skipped one token and three accounts out of thousands. Attackers used them [5]. Early sign: no last-used data.
- **Internal tokens outside normal policy.** Entra actor tokens had no issue logs, no revocation for 24 hours, and bypassed Conditional Access [3]. Early sign: "only our services use it."
- **Security that depends on a paid or missing log.** The State Department found the 2023 intrusion through a premium log [1]. Early sign: no sample event.
- **Risk scores without defined scales.** DREAD made guesses look calculated [9]. Early sign: undefined numbers.
- **Cause declared too early.** Microsoft published a crash dump theory, then found no such dump [1][2]. Early sign: no log supports it.

## What changes their mind
- An attack from the wrong identity that fails, repeated in CI.
- Proof that a leak has a small reach.
- For acceptance, Mozilla's scale: low risk can stay, high must be mitigated, with a fix recommended in 7 days. "Unknown" means collect data, not low [12].

## Blind spots
- **Trusting their own list.** Student teams using STRIDE found 36% of the threats, with 81% precision, and did not notice the gap [7]. More time did not help.
- **Following the standard as proof.** Formal analysis found an audience flaw in OpenID and OAuth specifications themselves [15].
- **Reviewing everything.** It delayed Snowflake projects by weeks [10].
- **Open disagreements:** experts or builders as modelers [9]. Mozilla avoids likelihood [12], others rate exploit difficulty [11]. New York credits it with 541 blocked intrusion attempts in 120 days [8], but one case is weak proof (my conclusion).

## Sources
1. [CSRB report, 2024](https://web.archive.org/web/20241230123728/https://www.cisa.gov/sites/default/files/2024-04/CSRB_Review_of_the_Summer_2023_MEO_Intrusion_Final_508c.pdf): keys, logs. Study.
2. [Microsoft MSRC](https://web.archive.org/web/20250117174923/https://msrc.microsoft.com/blog/2023/09/results-of-major-technical-investigations-for-storm-0558-key-acquisition/): validation gap. First-hand.
3. [Mollema](https://dirkjanm.io/obtaining-global-admin-in-every-entra-id-tenant-with-actor-tokens/): actor tokens. First-hand.
4. [Datadog](https://securitylabs.datadoghq.com/articles/exploring-github-to-aws-keyless-authentication-flaws/): role tests. First-hand.
5. [Cloudflare](https://blog.cloudflare.com/thanksgiving-2023-security-incident/): missed rotation. First-hand.
6. [Okta](https://sec.okta.com/articles/2023/11/unauthorized-access-oktas-support-case-management-system-root-cause/): log gap. First-hand.
7. [Scandariato et al.](https://lirias.kuleuven.be/retrieve/245643): STRIDE accuracy. Study.
8. [Stevens et al.](https://www.usenix.org/system/files/conference/usenixsecurity18/sec18-stevens.pdf): New York. Study.
9. [Shostack](https://shostack.org/files/papers/modsec08/Shostack-ModSec08-Experiences-Threat-Modeling-At-Microsoft.pdf): Microsoft method. First-hand.
10. [Salassi, Snowflake](https://semgrep.dev/blog/2021/appsec-development-keeping-it-all-together-at-scale/): scaling. First-hand.
11. [Trail of Bits](https://blog.trailofbits.com/2025/02/28/threat-modeling-the-trail-of-bits-way/): TRAIL. First-hand.
12. Mozilla [levels](https://infosec.mozilla.org/guidelines/risk/standard_levels), [RRA](https://infosec.mozilla.org/guidelines/risk/rapid_risk_assessment): acceptance. First-hand.
13. [RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.txt), IETF: JWT checks. Opinion, standard.
14. [RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.txt), IETF: token binding. Opinion, standard.
15. [OpenID Foundation](https://openid.net/notice-of-a-security-vulnerability/): audience flaw. First-hand.
