# SignalTrial website review

**Project UNKNOWN · 21 December 2026 · Private review**

The revised page transferred **24,408 fewer bytes** on the first load in the mobile lab test. The first content appeared about **304 ms sooner**. A separate accessibility scan found one landmark issue covering 34 elements on the original page. The same scan on the revised page found zero violations in the two states tested.

**Release status** — The changes are ready for review. The current audience remains owner-only. A hosted build was saved separately from deployment. Keep the private configuration in place until there is an explicit decision to launch publicly.

## 1. Before and after

The [comparison run](https://github.com/Shreyas-12-pr/Project-Unknown/actions/runs/50807891901/job/156798216903) measured the [original release](https://github.com/Shreyas-12-pr/Project-Unknown/tree/636409eb2f244d99c0bf88ef9896cd934b76ebd0) and the [revised application](https://github.com/Shreyas-12-pr/Project-Unknown/tree/81c657b6db6e1059fade89345ff95c8043d68dd2). The times below are medians of three mobile Lighthouse runs per version. Lower is better for time, bytes and layout shift.

| Measure | Original | Revised | Change |
| --- | ---: | ---: | --- |
| First Contentful Paint | 1,058 ms | 754 ms | 28.8% faster |
| Largest Contentful Paint | 1,637 ms | 1,531 ms | 6.5% faster |
| Total Blocking Time | 19 ms | 0 ms | 19 ms less |
| Cumulative Layout Shift | 0 | 0 | Stable |
| First-load transfer | 122,575 B | 98,167 B | 19.9% less |
| Initial HTML before compression | 144,664 B | 21,374 B | 85.2% less |
| Gzipped HTML | 49,362 B | 6,428 B | 87.0% less |
| Gzipped JavaScript | 68,699 B | 69,335 B | 636 B more |
| Gzipped CSS | 3,355 B | 3,956 B | 601 B more |

### Lighthouse results

| Mobile category | Original runs | Revised runs |
| --- | --- | --- |
| Performance | 100 / 100 / 100 | 100 / 100 / 100 |
| Accessibility | 100 / 100 / 100 | 100 / 100 / 100 |
| Best Practices | 100 / 100 / 100 | 100 / 100 / 100 |
| SEO | 100 / 100 / 100 | 100 / 100 / 100 |

All scores are out of 100. The original already reached the maximum in this comparison, even with missing landmark coverage. Earlier exploratory runs varied. The improvements are clearer in the load measurements, keyboard behavior and separate axe scans. Blocking time ranged from 12.5 to 24.5 ms originally and 0 to 2 ms after the changes.

**How to interpret this test** — Lighthouse 12.8.2 ran against two loopback copies rendered from the React components with the same esbuild and gzip settings. The revised copy exercised public metadata with the reserved domain `signaltrial.example`. The original had no indexing directive. The harness excludes the hosted framework, authentication, network location and server latency. The deployed private URL was never used for these scores. No visitors or search impressions were measured. Repeat under the final hosting conditions before drawing conclusions about production speed.

## 2. Accessibility and mobile use

The review targeted [WCAG 2.2 Level AA](https://www.w3.org/TR/WCAG22/). The following changes address the concrete paths people use to understand the product, run a comparison and prepare a draft.

| Area | Original experience | Revised experience |
| --- | --- | --- |
| Landmarks and reading order | Main content stopped after the introduction. Later sections fell outside landmarks. | A single main landmark contains the full page. One H1, named sections, nested headings and skip links support direct navigation. |
| Keyboard and focus | Several destinations were difficult to reach directly. Mobile navigation disappeared at narrow widths. | Skip to content or results, follow visible section links and use the gateway with Space. Focus indicators and wrapped navigation remain available on small screens. |
| Graphic and feedback | Reading the visual traces and inspecting changing totals required visual attention. | The current HTTP values and the reason they differ are in text. The switch exposes its checked state. Live status messages report the consequence and replay results. The duplicate illustration has empty alt text. |
| Demo and tables | Selection state, omitted clues and repeated controls lacked sufficient context. | Named groups, pressed presets, signal sources and units, the last-signal rule, text clues, captions and scoped headers describe the comparison without relying on color. |
| Contact and validation | The draft, limits and copy feedback were harder to follow. Offline errors depended on fleeting browser feedback. | Labeled choices, sample-size guidance and announced copy feedback accompany the draft. Invalid offline fields keep linked error text and native focus behavior. |
| Offline application | Screen changes, dialogs, progress, policy controls and saved runs could lose context. | Focus moves to new headings and dialogs. Escape returns to the invoking export button. The current step, progress, run identifiers, totals, empty results and monthly forecast are exposed. |
| Reports | Wide research tables and generated HTML lacked navigation or useful table context. | Named, keyboard-scrollable table regions and row headings improve research review. New workspace exports have section links, meaningful headings and private indexing metadata. |

The work addresses information and relationships (1.3.1), color and contrast (1.4.1, 1.4.3, 1.4.11), reflow and text spacing (1.4.10, 1.4.12), keyboard use (2.1.1), navigation and focus (2.4.1, 2.4.3, 2.4.7, 2.4.11), visible labels and target sizing (2.5.3, 2.5.8), error identification and instructions (3.3.1–3.3.3), and programmatic state and status (4.1.2, 4.1.3). The page also respects reduced motion and system colors.

### Contrast and test coverage

| Control boundary | Original | Revised |
| --- | ---: | ---: |
| Website select against white | 2.38 to 1 | 4.77 to 1 |
| Gateway switch against dark green | 2.73 to 1 | 6.70 to 1 |
| Offline text input against white | 3.03 to 1 | 4.68 to 1 |

These are sRGB contrast calculations from the styles. The target is 3 to 1 for necessary control boundaries and 4.5 to 1 for normal text. Check marks, words and state labels supplement color.

- **Website** — axe-core 4.11.4 ran WCAG A and AA tags through 2.2 plus best practices. The original had one best-practice rule with 34 affected elements and four inconclusive contrast checks. Both the revised desktop start and interactive 320 px state passed 53 applicable rules with zero violations or incomplete checks. A rule count is different from a count of WCAG criteria.
- **Reflow** — Chrome found no document-wide horizontal overflow at 320, 375, 768, 820, 1,024 or 1,440 CSS pixels. Repeated with expanded content, increased text spacing and 200% root font size. Data tables may scroll within their own regions.
- **Offline** — Checked workspace, mapping, policy, results, conflict details, export dialog, billing, history, commercial and invalid-form states, plus UNKNOWN-Review.html. No axe violations. Reflow passed at 320, 768 and 1,280 px. A nested landmark in the forecast surfaced during testing and was corrected.
- **Human review remains** — Five offline states had inconclusive automated contrast results. Style calculations gave at least 9.15 to 1 for the introductory label over the gradient, 5.89 to 1 for the decorative completion mark on three screens and 7.49 to 1 for the export tip. Inspect the rendered gradient, marks and dialog overlap on real devices. [W3C evaluation guidance](https://www.w3.org/WAI/test-evaluate/) explains the limits of automated testing.

## 3. Search intent and technical SEO

The original title, “SignalTrial — Project UNKNOWN”, identified the brand. The revised title, **SignalTrial | Test telemetry cuts with incident replay**, tells engineers what they can try. The description connects observability costs to a specific checkout outage. The original question in the main heading remains. The method heading, examples and FAQ now explain the test, its limits and the pilot.

### Keyword selection

This was qualitative research into search intent and terminology. The product has no public Search Console history. No search volume, traffic or ranking estimates are implied.

| Search intent | Evidence and wording | Where it helps |
| --- | --- | --- |
| Reduce observability costs without losing visibility | [Mezmo’s discussion of log volume and visibility](https://www.mezmo.com/learn/how-to-reduce-log-volume-without-losing-visibility) describes the trade-off engineers face. | A new FAQ walks through checking alert dependencies, replaying the incidents and verifying the bill. It links directly to the demo. |
| Telemetry cost management and observability cost optimization | [Logz.io’s cost-management guide](https://logz.io/blog/telemetry-cost-management/) covers where and how telemetry costs arise. | The description and pilot scope connect the renewal decision to the replay. The copy separates modeled weight from actual invoices. |
| Incident replay and telemetry cuts | The product can demonstrate a collector outage with two labeled incidents and display the lost clue. | The title, method, section links and replay show that task with a working example. |
| OpenTelemetry sampling | [OpenTelemetry’s sampling documentation](https://opentelemetry.io/docs/concepts/sampling/) describes trace selection. | The FAQ explains how this differs from testing sets of signals. It avoids implying a live sampling feature. |

### What search engines receive

The page keeps the existing root URL. Descriptive links point to the demo, method, pilot, results and FAQ. These are sections of one document. Listing each fragment as a separate page would duplicate the same content. The new [WebApplication](https://schema.org/WebApplication) JSON-LD describes the demo’s real features. No fabricated ratings, availability or savings claims were added. Open Graph and summary-card metadata share the page title and description.

| Setting | Owner review, the default | Approved public configuration |
| --- | --- | --- |
| Access | Existing host authentication | Requires a separate, authorized change on the host |
| Robots metadata | noindex, nofollow | index, follow |
| /robots.txt | Disallow crawling | Allow crawling and point to the sitemap |
| /sitemap.xml | HTTP 404 | XML with the single canonical root |
| Canonical and structured URL | Omitted | Verified HTTPS origin plus trailing slash |

The earlier source lacked these explicit publication settings. The code now reads `SIGNALTRIAL_PUBLIC_ORIGIN` from operator configuration. It never derives a canonical URL from incoming request headers. Both modes were exercised locally. Robots directives do not grant access or provide confidentiality. A crawler blocked by robots.txt may never read a noindex tag. Authentication remains essential during review.

The private page cannot compete in Google Search. After approval, [Google’s technical requirements](https://developers.google.com/search/docs/essentials/technical) still require accessible, indexable content and a successful response. Following [Search Essentials](https://developers.google.com/search/docs/essentials) and the [SEO starter guide](https://developers.google.com/search/docs/fundamentals/seo-starter-guide) improves eligibility. Neither indexing nor first position is guaranteed.

## 4. Performance and visual fidelity

- The original chart built 66 curves from 12,606 sample points in the page. Two local SVGs now preserve the illustration. The online image loads with the page. The offline image is requested when selected. The 570 by 350 aspect ratio reserves layout space. The generator verifies the curves against the original samples with a maximum measured deviation of 0.106 viewBox units.
- The demo reuses its calculated results and download text until the selected signals change. Inspecting another pair avoids repeating the full replay. Native controls, system fonts and local assets keep the site independent of third-party scripts.
- The managed production build still has 13 client JavaScript files. The sum of their individually gzipped sizes went from 123,727 to 123,774 bytes. CSS rose from 3,336 to 3,950 bytes. These are build inventory sizes. The browser loads a subset of available assets, so adding them together would give a misleading page-transfer estimate.
- Lighthouse still identified short cache lifetimes, a blocking stylesheet, unused runtime code and request chains in the lab fixture. The production build already specifies immutable caching for hashed framework files. Check compression, cache headers for the named SVGs, first response time and actual bundle usage on the final host before changing cache policies or splitting code.

## 5. Functional verification

The [website workflow](https://github.com/Shreyas-12-pr/Project-Unknown/actions/runs/50807891901) and [Python matrix](https://github.com/Shreyas-12-pr/Project-Unknown/actions/runs/50807891929) cover the measured application revision. The [review instructions](../../product_site/README.md) include commands to repeat the checks.

- Compared all **255 nonempty combinations** of eight signals against Python, including conflict identities, windows, lost sources and costs. Checked preset weights, the text report and draft recipients. The default Additive repair still weighs 29 units and fails 3 of 63 pairs.
- Exercised skip navigation, the gateway switch, a preset, custom signals, reset, a different conflict, the support draft preview and the FAQ in Chrome. The managed preview also showed a single main landmark, the correct private directive, the waveform, and both HTTP readings after keyboard restoration.
- Built the private site and passed TypeScript checks. The repository uses a reserved address for tests. The hosted source retains the approved recipient. No email was sent.
- The Linux Python 3.12 job ran **81 tests** successfully, including a browser journey covering imports, validation, billing, export privacy and commercial rehearsal. The Linux and Windows jobs passed on Python 3.10 and 3.12. Some platforms skip environment-specific tests. The local run skipped one browser test that ran successfully in Linux CI.
- The replay algorithms, billing rules, sample incidents, pilot terms and frozen experiment artifacts are unchanged. The standalone research review and newly issued workspace HTML exports received accessibility changes. Archived research evidence and its fingerprinted generator remain intact. Older reports do not acquire the new formatting automatically.

## 6. Remaining checks and release decision

### Before approving the changes

1. Use only the keyboard to skip navigation, toggle Gateway, select a preset, change a signal, inspect a conflict, download the text report and preview an email. Confirm visible focus, logical order and no traps. Try the copy fallback with clipboard permission denied. Leave the draft unsent.
2. Repeat the demo with NVDA or JAWS on Windows and VoiceOver or TalkBack on a phone. Confirm the switch state, totals, conflict, labels and errors are announced once and in a useful order. In the offline sample, open Export, press Escape and check focus returns to Export.
3. Test real browser zoom up to 400%, forced colors, reduced motion and a narrow phone in both orientations. Inspect the five contrast cases, focus visibility, long inputs, native selects and table scrolling with touch and keyboard. Check Safari and Firefox alongside Chrome. Record any failures before declaring WCAG conformance.
4. Review the proposed fee, claims, real draft recipient and private audience. Keep the origin unset and the audience owner-only unless public launch is separately authorized. A repository merge does not publish the site.

### Only after public launch approval

1. Confirm the final domain and ability to serve the approved page anonymously. Set the bare HTTPS origin in the build and serving environment. Rebuild and inspect the rendered root, robots and sitemap while signed out. Confirm HTTP 200, one self-canonical, the intended JSON-LD URL, no conflicting noindex header and no sign-in redirect. Keep offline reports and customer records private.
2. Verify the domain in [Search Console](https://search.google.com/search-console/about). Inspect the homepage, [submit the sitemap](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap) and check the selected canonical. Validate the structured data in the [Schema.org validator](https://validator.schema.org/). Review actual queries, impressions, clicks and click-through rates before changing the copy again.
3. Repeat mobile and desktop tests on the real host with [PageSpeed Insights](https://pagespeed.web.dev/). Once enough field data exists, evaluate the [Core Web Vitals](https://web.dev/articles/vitals) at the 75th percentile separately for mobile and desktop. Target LCP at or below 2.5 seconds, INP at or below 200 ms and CLS at or below 0.1. Lab blocking time cannot establish real interaction latency.
4. If visibility is wrong, restore owner-only access immediately. If functionality regresses, restore the previous approved build and recheck audience, demo results and draft recipient.
