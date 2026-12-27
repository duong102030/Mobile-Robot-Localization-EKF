# Academic Writing, Microsoft Word and PowerPoint Standards

For this project, verify experimental settings against the [simulation reference](../REFERENCE.md), equations against the [algorithm specification](../algorithm/algorithms.md) and numerical claims against the [validation results](../docs/test_plan.md). Use the [Markdown standards](../rules/rules_for_markdown.md) for repository guides.

## Choose the requested output

- Apply A1–A18 to academic and technical writing. Apply M1 to both formats. For Word reports, follow W1–W7. For PowerPoint, follow sections 1–25 below. Apply both only when both outputs are requested. Slide sizes, presentation fonts, animation rules and deck deliverables apply exclusively to PowerPoint.
- Follow the user's current brief and supplied template first. Preserve original data and distinguish observations, assumptions and illustrative examples. Never invent results or sources.
- These rules are written in English. Use the requested language for the deliverable. When editing an existing document, retain its language and established formatting unless instructed otherwise.

## Academic writing and research standards

Apply A1–A18 to academic reports, research seminars, theses, technical papers and research presentations. For slides, keep the main finding and essential qualifications visible. Use speaker notes for supporting detail. For editing tasks, preserve the author's argument and avoid changing the scope of the work.

P0 identifies essential requirements for the relevant task. Correct material errors before claiming completion. P1 identifies editorial improvements. Apply them when they improve clarity without distorting meaning. Skip inapplicable checks. Do not add sections solely to satisfy a checklist.

### A1. Academic style and document identity (P0)

Identify the document type, audience, research question and working language before writing. Use the same designation on the cover, in the abstract, in the body and in the conclusion. A master's research seminar may use “this study” or “this report”. Preserve mandated institutional wording in declarations and approval forms. Flag conflicts for review.

### A2. Sentence structure and coherence (P1)

Give each sentence a clear subject and action. Split sentences when a change of method, dataset or condition obscures the main claim. Connect related observations through their actual relationship, such as cause, contrast or sequence. Replace ambiguous references such as “the latter” with the specific method or metric where needed.

### A3. Vocabulary and technical terminology (P1)

Use one term for each concept and define abbreviations on first use. Distinguish position estimates from ground truth, commands from executed motion, and task acceptance from task completion. Preserve source identifiers and units exactly. Use quantitative descriptions for claims such as “faster”, “accurate” or “robust” whenever the evidence permits.

### A4. Avoid formulaic prose (P0)

Open with a specific problem, observation or research question. Remove generic introductions, routine praise and transitions that add no information. Select the paragraph structure that fits the argument. Retain repeated terminology and standard equation labels when they help precision. Do not impose arbitrary sentence lengths or synonym substitutions.

### A5. Paragraph development (P1)

Develop one connected idea per paragraph. Put evidence near the claim it supports and explain why the evidence matters. When consecutive sentences merely list files, components or procedures, explain how they interact or use a compact table. Use the surrounding text to interpret a table rather than reciting its rows.

### A6. Engineering reasoning (P0)

Explain the constraint that motivated a design choice, how the mechanism addresses it and the trade-off it introduces. Distinguish documented design decisions from possible explanations inferred during review. If the choice is undocumented, describe the observable behavior and identify what would establish the rationale. Never invent the author's motivation.

### A7. Critical analysis (P0)

Check whether the experiment answers the research question. Identify competing explanations and uncontrolled variables. When comparing methods, inspect fleet size, assignments, payloads, routes, limits, noise, faults and software versions as relevant. If several conditions differ, describe the observed outcomes separately and propose a controlled comparison.

### A8. Evidence and traceability (P0)

Trace each consequential claim to a figure, table, equation, publication, source file or run record. Record the relevant version, scenario, seed, date and units when available. Distinguish data quoted from the report from results independently reproduced. If only a PDF was supplied, identify the reported evidence and avoid implying access to underlying logs or source code. Investigate discrepancies before combining datasets.

### A9. Interpretation of experimental data (P0)

Define each metric, threshold, denominator, sample size and aggregation method. State whether a value is measured, simulated, derived or illustrative. Recalculate derived quantities where inputs are available and round at the end. Distinguish a per-run average from a pooled ratio. Explain practical significance, variability and uncertainty. Reserve claims of statistical significance for supported analyses.

**Worked editorial example from the warehouse simulation report, Table 6.1.** For seed 42, at least two robots had commanded speeds above 0.05 m/s for 71.40 s of a 94.25 s run. The resulting 75.76% measures command overlap. A claim of a 75.76% improvement in throughput would require a baseline and comparable operating conditions. Use these values only for this example. Never transfer them to another dataset.

### A10. Original contribution and authorial voice (P0)

Separate existing algorithms and third-party tools from the author's implementation, modifications, experiments and analysis. Attribute work to the correct person or team. Preserve the author's verified observations and preferred voice. Distinguish implementation of a published method from a claim of methodological novelty. Ask for missing information only when it materially affects attribution or correctness.

### A11. Literature review and research gap (P0)

When a review is in scope, group related studies by problem, assumptions, method and evaluation. Compare the most relevant approaches and explain the remaining question the present work addresses. Limit gap claims to the literature actually reviewed. Verify citations and bibliographic details against available sources. Do not invent a gap, set an arbitrary reference quota or cite a paper solely from its title.

### A12. Mathematical interpretation (P0)

Apply M1 to every displayed formula. Explain what the formula calculates, why it applies and what the result means for the system. Define all symbols locally with their units. State reference frames, signs, domains and assumptions where relevant. Distinguish mathematical identities, model assumptions and empirical relationships. Use a worked substitution where it clarifies the reasoning. Check that the numerical result supports the interpretation.

### A13. Limitations and scope (P0)

State the model, operating range and experimental conditions that bound each major conclusion. Explain how a limitation affects interpretation and identify a useful follow-up test. Zero observed collisions in three simulated runs supports a statement about those runs only. Claims about real-world safety require separate evidence. Explain the acceptance criterion for fault tests where stopping and retaining a resource may be the intended response.

### A14. Scientific integrity and authorship (P0)

Preserve attribution, citations, uncertainty and contradictory findings. Never fabricate results, author experiences, references, approvals or declarations. Follow applicable institutional rules for assistance and disclosure. Preserve revision history where available. Evaluate writing through accuracy, clarity and independent reasoning. Do not optimize for detector scores, introduce deliberate errors or promise a particular AI-detection result.

### A15. Vietnamese academic writing (P0 for Vietnamese text)

Use precise Vietnamese appropriate to the discipline. Prefer concrete verbs and explicit subjects when responsibility matters. Avoid redundant introductory phrases and repeated connectors. Define translated terms and abbreviations consistently. For example, distinguish “robot nhận lệnh chuyển động” from “robot thực sự di chuyển”. Preserve Vietnamese diacritics, formal names and the required decimal convention. Use “Trong đó” for local symbol definitions.

### A16. English academic writing (P0 for English text)

Use idiomatic technical English. Use the past tense for completed trials and the present tense for general relationships or what a table shows when appropriate. Choose active or passive voice according to the relevant actor. Check articles, agreement, tense, spelling convention and terminology. Prefer “The controller issued a stop command” when the evidence records only the command. Use “The robot stopped” only when motion data support that conclusion.

### A17. Consistency across sections and languages (P0)

Map each objective to a method, result and conclusion or mark it as unresolved. Cross-check abstracts, tables, figures, captions, discussion and conclusions for matching units, run identifiers, dates, counts and limitations. For bilingual abstracts, compare the claims sentence by sentence. Preserve differences between separate experiments even if they share a seed. If the user requests both a report and slides, carry the same scope and uncertainty into both.

### A18. Academic review before delivery (P0)

Review the actual deliverable against these checks. Correct issues within scope and report material uncertainties with section or page references. Apply the review internally unless a separate report is requested.

- [ ] Document identity, language and institutional wording are consistent.
- [ ] Each research question has a supported answer or an explicit unresolved status.
- [ ] Methods, assumptions, author contributions and sources are distinguishable.
- [ ] Numerical claims agree with the cited evidence, metric definitions and units.
- [ ] Formulas satisfy M1 and interpretations stay within the evidence.
- [ ] Related work and research gaps are supported when applicable.
- [ ] Repetitive wording, ambiguous references and unintended placeholders have been reviewed.
- [ ] Results, limitations and translations agree across all requested outputs.
- [ ] Validation distinguishes completed checks from untested claims.

Use PASS, FAIL, NOT TESTED or NOT APPLICABLE for reported checks. Identify any correction that changes the meaning of a technical claim. Never silently resolve missing evidence by guessing.

## M1. Mathematical presentation for both Word and PowerPoint

Apply these requirements to every displayed formula, including equations in worked examples and appendices.

1. **Explain the relationship.** Introduce the quantity being calculated, the purpose of the formula and any assumptions needed for it to hold. State the coordinate frame, sign convention or time interval when relevant.
2. **Typeset the equation.** Use a separate, centered, editable Office Math equation in Word and PowerPoint wherever supported. Render fractions, roots, powers, subscripts, vectors and matrices with mathematical formatting. Use italic variables and upright unit symbols. Keep raw LaTeX and source code out of the rendered document. Disclose any necessary fallback.
3. **Define every symbol immediately below the equation.** Use “Where” in English or “Trong đó” in Vietnamese. Give the output first, then the inputs in reading order. Use one line per symbol or an editable table with columns for symbol, physical or mathematical meaning, and unit. Define constants, coefficients, subscripts, indices and nonstandard operators. Give index ranges and vector or matrix dimensions when relevant. Mark dimensionless quantities explicitly. Include known numerical values and their units when supplied. Never invent missing values.
4. **Interpret the result.** Explain what the relationship or computed result means in context. For a numerical example, show substitution, unit conversion and the final value with appropriate precision. Identify illustrative data.
5. **Keep definitions visible.** Keep each formula and its definitions together on the same page or slide. A group of adjacent equations may share a single definition block if it covers all symbols unambiguously. Repeat definitions on a new page or slide when needed for independent reading. Use additional slides for long derivations.

### Worked example for a mobile robot

For a robot moving along a fixed axis, the final signed velocity equals the initial signed velocity plus the change over the same interval.

$$
v_f = v_i + \Delta v
$$

#### Where

- $v_f$ is the final velocity along the axis (m/s).
- $v_i$ is the initial velocity along the same axis (m/s).
- $\Delta v$ is the signed change in velocity during the interval (m/s).
- The subscripts $i$ and $f$ denote the initial and final instants. The symbol $\Delta$ denotes a finite change.

With illustrative values of $v_i = 0.8\,\mathrm{m/s}$ and $\Delta v = 0.2\,\mathrm{m/s}$, the substitution gives

$$
v_f = 0.8\,\mathrm{m/s} + 0.2\,\mathrm{m/s} = 1.0\,\mathrm{m/s}.
$$

The robot ends the interval moving in the positive direction at 1.0 m/s.

### Equation acceptance checks

- [ ] Each formula has a purpose, a typeset expression and local definitions matching the exact notation.
- [ ] Both sides have the same dimensions. Terms added or subtracted represent compatible quantities expressed in consistent units. Flag incompatible input and request clarification if its meaning is ambiguous.
- [ ] Numerical substitutions, conversions, signs, precision and interpretation have been checked.
- [ ] Equations and definitions are readable together after rendering. Report editability and any untested checks separately.

## W1. Editable Word structure

Deliver an editable .docx. Inspect the source template, section breaks, style definitions, numbering, fields, bookmarks and citation manager before editing. Preserve working structures and user edits. Keep the source intact unless an in-place update is requested.

| Element | Required Word implementation |
|---|---|
| Cover title | Title or the template's cover style |
| Chapters | Heading 1 |
| Sections | Heading 2 |
| Subsections | Heading 3 |
| Body | Normal or a named body style |
| Contents heading | TOC Heading, excluded from its own contents |
| Generated entries | TOC 1, TOC 2, TOC 3 |
| Figure and table captions | Caption with a separate SEQ field per label |
| Page numbers | PAGE in the appropriate header or footer |

Use the equivalent built-in styles in localized Word installations. Apply paragraph styles to complete paragraphs in the main document body. Keep headings outside tables and text boxes so they appear in the Navigation Pane. Use genuine heading levels in sequence. Never simulate headings with font size or bold alone.

## W2. Numbering and layout

- Link one multilevel list to Heading 1–3 when numbered headings are needed. Use 1, 1.1 and 1.1.1 by default. Restart lower levels under each new parent. Never type these prefixes into the title text. Keep covers and unnumbered front matter out of the chapter sequence.
- Set fonts, paragraph spacing, alignment and indentation through styles. Use Keep with next for headings, widow/orphan control for body paragraphs and Page break before for chapters that must start on a new page. Avoid empty paragraphs for positioning.
- Follow the institutional template. In its absence, suggested report defaults are A4, 25 mm margins, 12 pt Times New Roman body, 1.5 line spacing and 16/14/12 pt bold headings. These defaults are adjustable.
- Use section breaks for distinct page formats, orientation or numbering. Configure Link to Previous and numbering restarts deliberately. If requested, hide the cover number, use Roman numerals for preliminary pages and restart Arabic numbering at 1 for the main text.

## W3. Automatic table of contents

For a report with a contents page, insert a real Word TOC field. Include Heading 1–3 by default. Respect any requested depth or template mappings. Example field instruction follows.

```text
TOC \o "1-3" \h \z
```

Use Word's field API or valid OOXML field structures. Literal braces and field instructions typed as regular text do not create a field. Keep generated results unlocked and editable through Update Field. Use TOC styles for indentation, tab leaders and aligned page numbers. Never hand-type contents entries or manually patch the generated result. Keep the contents title outside the indexed hierarchy.

## W4. Captions, lists and references

- Use Insert Caption or an equivalent SEQ field for each figure, table and numbered equation. Keep label identifiers consistent with the document language. Put captions below figures and above tables unless the template specifies otherwise. Keep each caption on the same page as its object.
- Generate lists of figures and tables from their respective caption labels when requested. For English labels use the field instructions below. Match each list identifier to its caption sequence exactly.

```text
SEQ Figure \* ARABIC
SEQ Table \* ARABIC
TOC \h \z \c "Figure"
TOC \h \z \c "Table"
```

- Use Word Cross-reference or REF and PAGEREF fields targeting stable, unique bookmarks. Bookmark the label and number together when the sentence refers to both. Preserve bookmarks across edits. Never hard-code a changing object number or page in prose.
- Use editable Word tables with repeating header rows where applicable. Use native Office Math equations where practical. Preserve existing citation fields and bibliography tools. Report any unavoidable loss of editability.

## W5. Generation and refresh

When generating OOXML, ensure styles, numbering definitions and references resolve. For complex fields, emit matching begin, instruction, separator, cached result and end elements. Keep fields unlocked. Preserve field codes when saving. Request refresh on open where appropriate and supported. Do not assume this setting proves Word has refreshed the file.

Refresh numbering, captions and cross-references before rebuilding indexes. Repaginate and refresh again if page counts change. Save current field results where supported. Check headers, footers, text boxes and tables separately when needed. Export a PDF only when requested, after verifying pagination.

## W6. Acceptance tests

Apply A18 and M1 to the final content where applicable.

Run applicable tests on a disposable copy. Preserve the clean deliverable.

1. Confirm headings appear at the right levels in the Navigation Pane. Rename one Heading 2, insert a sibling and move a section. Verify numbering and restart behavior.
2. Choose References > Update Table > Update entire table. Confirm renamed and inserted entries, hierarchy, links and page numbers. Check that the contents title is absent.
3. Insert a caption ahead of an existing item. Update fields and check the list, in-text number and page reference. Check for missing bookmarks and unresolved reference messages.
4. Inspect the rendered document for clipped text, isolated headings, split captions, empty pages and inconsistent numbering. Reopen after saving and confirm that fields remain live.
5. Record PASS, FAIL, NOT TESTED or NOT APPLICABLE for relevant checks. XML inspection confirms structure only. Report the actual renderer and any untested Word desktop behavior. Do not claim interactive testing based on a PDF or XML inspection.

## W7. Handoff

Supply the requested Word file and briefly explain how to update it. In desktop Word for Windows, select the main body with Ctrl+A and press F9. Select Update entire table when prompted. To refresh the contents directly, click inside it and use References > Update Table > Update entire table. Refresh other document areas separately if needed. Never unlink fields during delivery.

---

## Technical PowerPoint Presentation Standards

### 1. Scope and normative language

These instructions govern the planning, generation, modification, rendering, and validation of professional PowerPoint presentations in this workspace. They apply to academic research, engineering, robotics, embedded systems, IoT, software architecture, and technical demonstrations.

- **MUST / MUST NOT:** mandatory requirement or prohibition.
- **SHOULD / SHOULD NOT:** recommended practice; deviations require a documented reason when material.
- **MAY:** optional practice.

Explicit user requirements and approved institutional templates take precedence over the design defaults in this document. Technical accuracy, source integrity, and honest reporting of validation limitations remain mandatory. The presentation is intended for oral delivery, not merely a report converted into slides. Use English by default unless the user specifies another presentation language.

### 2. Core objectives

- MUST prioritize technical accuracy, audience comprehension, logical structure, readability, and visual consistency.
- MUST establish one primary message per slide and a coherent narrative across slides.
- MUST distinguish verified facts, assumptions, illustrative examples, simulation results, physical experiments, and proposed future work.
- MUST NOT fabricate measurements, references, specifications, implementation status, screenshots, or experimental results.
- SHOULD use diagrams, charts, illustrations, equations, and purposeful animation instead of dense prose.
- SHOULD adapt the level of detail and slide count to the audience and allocated presentation duration.

### 3. Inputs and evidence

- Inspect relevant user-provided documents, source code, datasets, configuration files, simulation artifacts, and templates before drafting.
- Preserve original source files and datasets; never overwrite them without authorization.
- Derive technical claims from available evidence. Resolve conflicting information or explicitly record uncertainty.
- Maintain a source-to-slide mapping for consequential technical claims, equations, figures, and results.
- Do not infer completed implementation solely from a design document or a proposed architecture.
- If important inputs are missing, use clearly labeled assumptions or omit unsupported claims; document the gap.

### 4. Presentation narrative and structure

Select and combine sections according to the scope; do not mechanically include every section:

1. Title and identification
2. Agenda / presentation roadmap
3. Background and motivation
4. Problem statement and research gap
5. Objectives and contributions
6. Theoretical background
7. Proposed methodology
8. System architecture
9. Hardware and software design
10. Mathematical modeling
11. Algorithms and control strategy
12. Implementation
13. Simulation / experimental setup
14. Results and analysis
15. Discussion and limitations
16. Future work
17. Conclusion
18. References
19. Q&A
20. Appendix

The problem, objectives, methods, evaluation criteria, results, and conclusions MUST correspond to one another. Each section SHOULD have a clear transition to the next. Use appendix slides for detailed derivations, large tables, and extensive implementation details.

### 5. Slide dimensions and layout system

| Property | Default |
|---|---|
| Aspect ratio | 16:9 widescreen |
| Slide size | 13.333 × 7.5 inches (approximately) |
| Orientation | Landscape |
| Horizontal safe margin | ≥ 0.4 in |
| Vertical safe margin | ≥ 0.3 in |
| Content alignment | Consistent grid |
| Footer and slide number | Unobtrusive, bottom area; number at bottom right |
| Primary output | Editable `.pptx` |

- Use a reusable slide master, theme, or equivalent layout abstraction.
- Align objects to a consistent grid and preserve whitespace.
- Prevent unintended overlap, clipping, overflow, and off-slide objects. Intentional layering, full-bleed backgrounds, and animation effects are permitted when validated.
- Reserve space for captions, citations, footers, and speaker-relevant annotations.
- Do not shrink an overcrowded slide to fit; simplify or split it.
- Choose layouts based on content: text and illustration, comparison, full-width diagram, chart, process flow, result summary, or section divider.

### 6. Typography

Use at most two primary font families, excluding specialized mathematical and code fonts. Recommended defaults: Aptos or Arial for general text, Cambria Math for equations, and Consolas or JetBrains Mono for code. Use compatible fallbacks and verify actual rendering.

| Element | Recommended size |
|---|---:|
| Presentation title | 40–48 pt |
| Section title | 36–44 pt |
| Slide title | 28–36 pt |
| Subtitle | 22–28 pt |
| Main body | 20–26 pt |
| Secondary body | 18–22 pt |
| Equations | 20–28 pt |
| Tables | 16–20 pt |
| Chart labels | 14–18 pt |
| Captions and references | 12–16 pt |
| Footer | 10–12 pt |

- Maintain a consistent visual hierarchy and use sentence case for titles by default.
- Use bold selectively; avoid decorative fonts and excessive emphasis.
- Main content SHOULD remain at least 18 pt. Smaller text is reserved for supporting details and must remain readable at presentation scale.
- Verify text wrapping, line spacing, glyph support, and mathematical symbol rendering.

### 7. Color and visual identity

Default light technical theme (override for approved branding):

| Role | HEX |
|---|---|
| Primary / navy | `#0F172A` |
| Secondary / technical blue | `#2563EB` |
| Accent / cyan | `#0891B2` |
| Background | `#FFFFFF` |
| Alternate background | `#F8FAFC` |
| Primary text | `#1E293B` |
| Secondary text | `#64748B` |
| Success | `#16A34A` |
| Warning | `#D97706` |
| Error | `#DC2626` |
| Borders | `#CBD5E1` |

- Use consistent semantic colors across diagrams, equations, charts, and animations.
- Target at least 4.5:1 contrast for normal text and 3:1 for large text; verify actual foreground/background combinations rather than assuming palette entries are compliant.
- Do not rely on color alone: use labels, symbols, patterns, or line styles.
- Avoid unnecessary gradients, shadows, 3D effects, and decorative visual clutter.

### 8. Content density and readability

- Each slide MUST communicate a primary takeaway.
- Prefer approximately 3–5 concise main points when a bullet layout is appropriate; avoid arbitrary bullet counts for diagrams or results slides.
- Use meaningful titles that express the slide's purpose or finding.
- Avoid copying report paragraphs verbatim. Put detailed explanations in speaker notes or appendices.
- Keep a clear visual reading order. Group related content and maintain separation between unrelated groups.
- Introduce acronyms and technical terminology before relying on them.

### 9. Images and illustrations

- Use relevant, high-quality images that explain concepts, demonstrate behavior, identify hardware, or support evidence.
- Prefer SVG or editable native shapes for technical illustrations; use sufficiently high-resolution PNG or JPEG when appropriate.
- Preserve aspect ratio. Avoid distortion, excessive cropping, pixelation, and unauthorized watermarks.
- Verify image licensing and attribution when required; record source URLs or local paths.
- Clearly label generated conceptual illustrations as illustrative when they might be confused with actual hardware or experimental evidence.
- Use captions, callouts, arrows, and annotations to identify important features.
- Do not substitute decorative imagery for necessary technical content.
- Provide meaningful alternative text for key visuals when supported.

### 10. Technical diagrams and architecture

Use system architecture diagrams, hardware block diagrams, software architecture diagrams, data-flow diagrams, sequence diagrams, state machines, flowcharts, network topologies, control block diagrams, and signal-flow diagrams as appropriate.

- Clearly identify components, boundaries, roles, interfaces, and flow directions.
- Label protocols and interfaces such as MQTT, HTTP, TCP/IP, UART, SPI, I2C, CAN, Ethernet, GPIO, and PWM when relevant.
- Distinguish hardware, firmware, application software, network infrastructure, and external services.
- Prefer left-to-right or top-to-bottom organization; minimize crossing connectors and ambiguous arrows.
- Distinguish data, control, power, and feedback paths using labels and consistent line styles.
- Use legends when symbols or line types are not self-explanatory.
- Prefer editable PowerPoint shapes and connectors for diagrams requiring future modification.
- For complex diagrams, provide a high-level overview before detailed views.
- Verify diagrams against the actual architecture and implementation; identify proposed components explicitly.

### 11. Mathematical equations and scientific notation

- Use standard mathematical notation and consistent symbols throughout.
- Prefer editable native PowerPoint equations / Office Math Markup Language (OMML) where supported. LaTeX MAY serve as the source representation. Use high-quality vector rendering when editable equations are unavailable and disclose the limitation.
- Do not present complex equations as unformatted plain text or screenshots of low quality.
- Define every variable, parameter, coordinate frame, and applicable unit at first use.
- Distinguish scalars, vectors, matrices, indices, and operators consistently.
- Verify derivations, numerical calculations, signs, dimensions, and assumptions.
- Pair equations with physical interpretation, diagrams, or graphs where useful.
- Break complex derivations into progressive steps; place complete derivations in the appendix when necessary.
- Number equations when cross-referencing is required. Preserve equation source files for reproducibility.

### 12. Tables

- Use tables for structured comparisons, parameters, and numerical results, not as a default layout for prose.
- Include meaningful headers and units. Maintain consistent precision and alignment.
- Distinguish header rows and highlight important values without excessive decoration.
- Avoid dense grids and unnecessary borders; split large tables or move details to the appendix.
- Prefer editable native tables over screenshots.
- Preserve the meaning of missing values; do not replace missing measurements with zero.

### 13. Charts, simulation, and experimental results

| Analytical purpose | Recommended chart |
|---|---|
| Time-dependent behavior | Line chart |
| Performance comparison | Bar chart |
| Distribution | Histogram or box plot |
| Correlation | Scatter plot |
| Spatial trajectory | XY plot |
| Frequency response | Bode plot |
| Algorithm convergence | Line chart |
| Multivariable patterns | Heatmap |

- Label axes, units, legends, and relevant test conditions.
- Use consistent scales for comparable plots. Avoid misleading axis ranges, unjustified smoothing, and decorative 3D charts.
- Clearly distinguish measured, simulated, theoretical, and illustrative data.
- Include uncertainty, error bars, sample counts, and confidence intervals when applicable and supported.
- Explain what each result demonstrates and connect it to evaluation criteria.
- Preserve source datasets and plotting scripts. Prefer editable charts when supported; use vector plots for specialized scientific visualization.
- Never fabricate or silently alter experimental results. Document preprocessing and transformations.

### 14. Source code and algorithms

- Show only code necessary to explain the concept; prefer approximately 8–15 lines per slide when practical.
- Use a monospaced font, correct indentation, and consistent syntax highlighting.
- Prefer pseudocode, diagrams, or animated execution traces when they communicate better than full source code.
- Highlight important operations and explain inputs, outputs, decision points, and complexity when relevant.
- Distinguish pseudocode from executable code. Verify examples against the implementation.
- Move extensive code into appendices or accompanying source files.

### 15. References and attribution

- Use a consistent citation style, preferably IEEE for engineering presentations unless otherwise specified.
- Cite external claims, figures, adapted diagrams, equations, datasets, and research findings as appropriate.
- Place compact source identifiers on relevant slides and full bibliographic entries in the references section.
- Prefer peer-reviewed research, official documentation, standards, and manufacturer datasheets.
- Verify bibliographic metadata and links when possible; disclose unverifiable references rather than inventing them.
- Distinguish original work, adapted material, and reproduced figures. Respect applicable licensing and attribution requirements.

### 16. Academic and engineering requirements

- Define the research problem, practical significance, objectives, and contributions.
- Describe assumptions, constraints, methodology, hardware/software configuration, and reproducible evaluation conditions.
- Use measurable evaluation criteria and discuss limitations and sources of error.
- Separate implemented features from planned features, and simulated performance from physical validation.
- Conclusions MUST be supported by evidence and MUST NOT overstate the results.

### 17. Technical animation and dynamic visualization

#### 17.1 Objective and mandatory planning decision

Technical animation is a core presentation capability, not a decorative afterthought. During slide planning, evaluate every slide for dynamic visualization. When movement, causality, timing, state changes, or sequential processing are important to understanding a concept, the agent MUST implement a purposeful animated demonstration or document why it cannot be reliably delivered and provide an appropriate fallback.

A static arrow alone is not an animated data flow. Do not label a static diagram, static slide export, or unimplemented animation specification as a completed animation.

#### 17.2 Candidate scenarios

- Communication protocols and moving packets: MQTT, TCP/IP, UART, SPI, I2C, CAN, Ethernet.
- Client/server exchanges, message routing, acknowledgments, retries, and error handling.
- Embedded execution, interrupts, RTOS scheduling, and state transitions.
- Robot motion, trajectory tracking, path planning, fleet coordination, and collision avoidance.
- UWB ranging, multilateration, localization, and sensor fusion.
- Feedback control, signal propagation, mathematical transformations, convergence, and mechanical motion.

#### 17.3 Animated data-flow diagrams

- Keep architecture components and connector paths stable while moving visual packet or signal objects along the correct paths.
- Clearly identify sources, destinations, protocols, message types, and direction.
- Highlight components when they transmit, receive, or process data.
- Synchronize labels, status indicators, payloads, and state changes with movement.
- Distinguish requests, responses, acknowledgments, and errors when relevant; do not invent protocol exchanges.
- Represent concurrent activity when it matters. Do not imply serialized execution where the actual mechanism is concurrent.
- Keep moving objects and labels readable throughout the entire animation.
- Label playback speed as illustrative unless derived from verified system timing.

#### 17.4 Example: MQTT telemetry — required pattern for similar communication slides

This is an illustrative architecture, not a claim about any particular project:

```text
IoT Device / Publisher       MQTT Broker         Backend / Subscriber       Dashboard
         |                        |                       |                     |
         |---- MQTT PUBLISH ----->|                       |                     |
         |                        |---- MQTT PUBLISH ---->|                     |
         |                        |                       |---- WebSocket ---->|
```

Assume connections are established and the backend has subscribed to the topic before telemetry publication. The dashboard transport is illustrative and MUST be replaced with the actual transport if known.

Example topic: `robot/01/telemetry`

Example application payload (illustrative):

```json
{"robot_id": 1, "x_m": 2.5, "y_m": 4.2, "status": "moving"}
```

| Stage | Visible behavior | Trigger |
|---|---|---|
| 0 | Architecture and direction arrows visible; no moving packet | Slide entry |
| 1 | Device highlights; telemetry payload appears | On click |
| 2 | PUBLISH packet travels from device to broker | After previous |
| 3 | Broker highlights; matching subscriber route is emphasized | After previous |
| 4 | Forwarded PUBLISH packet travels from broker to backend | On click or after previous |
| 5 | Backend highlights; application data is processed | After previous |
| 6 | Dashboard update travels along the application transport; display changes | After previous |

- Use a separately identifiable packet object, such as a small labeled envelope or rectangle.
- Use motion paths for the packet and emphasis effects for component activity when native animation is available.
- Preserve a meaningful final state, with the completed route and updated dashboard visible.
- Do not imply that MQTT always uses acknowledgments. If QoS is shown, represent the appropriate QoS exchange accurately for each relevant link. Broker-to-subscriber delivery QoS may differ from publisher-to-broker QoS.
- Do not present WebSocket as a mandatory part of MQTT; it is one possible application transport in this example.

#### 17.5 Algorithm and state visualization

Show initial conditions, input, intermediate states, decisions, iterations, and final results. The animation MUST follow the algorithm actually being described.

For A* or other path planning, show relevant start/goal states, obstacles, explored nodes, cost evaluation, and selected path. For fleet coordination, show task assignment, robot movement, conflict detection, reservations, waiting, replanning, and completion as applicable. For RTOS and state machines, show the actual scheduling policy or transition conditions rather than an invented execution order.

#### 17.6 Mathematical and robotics animation

- Synchronize geometry, variable values, equations, vectors, graphs, and coordinate frames.
- Preserve correct mathematical relationships and meaningful units.
- For UWB, distinguish ranging message exchanges from localization calculations; label assumptions and uncertainty.
- For robot motion, maintain valid coordinate frames, movement directions, kinematics, and collision constraints.
- Prefer replay of actual simulation traces when available. Label synthetic demonstrations and illustrative timing.
- Do not present a conceptual animation as an experimentally validated result.

#### 17.7 Implementation selection

Select and verify the implementation capability before committing to an animation method. Preferred order depends on the technical scenario:

| Scenario | Preferred approach | Alternative |
|---|---|---|
| Packet or signal movement | Native motion path | Embedded MP4 / staged slides |
| Component activation | Native emphasis / appear | Embedded video / staged slides |
| Sequential explanation | Native appear / fade | Sequential slides |
| Robot trajectory | Native motion path or Morph | Simulation recording / generated MP4 |
| Complex algorithm | Manim or trace-driven animation | Staged slides |
| Mathematical transformation | Manim or native reveal | Embedded MP4 |
| Continuous simulation | Embedded MP4 | Animated GIF for short loops |

- Prefer native PowerPoint animations for editable, presenter-controlled object motion when supported and verified.
- Native techniques MAY include Motion Path, Appear, Fade, Wipe, Emphasis, and Grow/Shrink. Morph is a slide transition, not an object-level animation.
- Use Windows PowerPoint COM Automation or VBA when available and appropriate. The delivered `.pptx` SHOULD play without requiring macros or external scripts.
- Direct OOXML animation authoring MAY be used by a capable implementation, but MUST be validated for correctness and playback compatibility.
- Do not assume that a slide-generation library supports native animation through its high-level API. Verify the installed version and actual output.
- Use embedded MP4 for complex generated animations when native effects are unsuitable; prefer broadly compatible H.264 video and AAC audio if audio is needed. Silent demonstrations do not require audio tracks.
- Use animated GIF only when limited colors, looping, and reduced playback control are acceptable.
- Sequential slides are the reliable static fallback; they MUST NOT be misrepresented as continuous motion. Morph-based sequences count as motion only when the transition is actually implemented and supported.
- Never rely on a browser widget, remote webpage, or external video URL as the sole implementation of required offline animation.

#### 17.8 Timing and presenter control

| Effect | Suggested presentation duration |
|---|---:|
| Component activation | 0.2–0.5 s |
| Packet motion | 0.8–1.5 s per link |
| State change | 0.3–0.8 s |
| Object motion | 1–3 s |
| Algorithm step | 0.5–1.5 s |
| Complex demonstration | 5–15 s, or longer if justified |
| Slide transition | 0.3–0.7 s |

These values are illustrative presentation defaults, not system latency specifications.

- Prefer On Click for explanatory stages, With Previous for simultaneous effects, and After Previous for related automatic substeps.
- Use automatic playback only when it supports the presentation narrative.
- Avoid uncontrolled infinite loops, unnecessary delays, flashes, distracting effects, and excessively fast movement.
- Provide an appropriate way to pause, restart, or advance complex demonstrations when the chosen format supports it.
- Ensure critical information remains understandable without motion, including in static exports and reduced-motion use cases.

#### 17.9 Animation storyboard and asset metadata

Before generating a dynamic slide, record at least:

- Slide ID and learning objective.
- Initial and final states; participating objects and stable object IDs.
- Paths, execution order, trigger conditions, durations, and synchronization.
- Protocol or algorithm source; illustrative or measured timing classification.
- Implementation method, source asset path, and static fallback.
- Playback validation status and known compatibility limitations.

Example machine-readable configuration (illustrative, not a library API):

```json
{
  "slide_id": "mqtt_telemetry_flow",
  "objective": "Explain MQTT publish/subscribe telemetry routing",
  "timing_basis": "illustrative",
  "implementation_preference": "native_motion_path",
  "steps": [
    {"object": "packet_device_broker", "from": "device", "to": "broker", "trigger": "on_click", "duration_s": 1.2},
    {"object": "packet_broker_backend", "from": "broker", "to": "backend", "trigger": "after_previous", "duration_s": 1.2},
    {"object": "dashboard_update", "from": "backend", "to": "dashboard", "trigger": "after_previous", "duration_s": 1.0}
  ],
  "fallback": "annotated_static_diagram"
}
```

#### 17.10 Dynamic quality and playback validation

- Verify path coordinates, direction, object visibility, layering, trigger order, timing, final state, and readability at intermediate frames.
- Inspect native animation timing definitions and media relationships when programmatic inspection is possible.
- Test actual slide-show playback in the intended PowerPoint environment when available. Static PDF/PNG rendering alone does not validate animation playback.
- Verify embedded media can play offline, and check that no required assets are linked only to local absolute paths.
- For videos/GIFs, inspect representative frames, duration, encoding, and the intended start/end/loop behavior.
- For native animations, verify presenter controls and effect sequencing in slide-show mode, not merely the existence of XML elements.
- If target playback cannot be tested, report `NOT TESTED` and provide the exact limitations and manual verification steps. Do not claim successful playback.
- Provide a static fallback containing essential information for PDF export. If the first animation frame omits important information, generate a dedicated static export or summary slide.

### 18. Speaker notes and delivery

- Provide notes for complex technical slides and all dynamic demonstrations unless explicitly excluded.
- Include the key message, omitted technical details, assumptions, transitions, and interpretation of results.
- For animated slides, identify click cues, expected behavior, and explanations for each stage.
- Notes should support oral delivery, not merely duplicate visible text.
- Estimate total presentation time when a duration is specified; clearly distinguish estimates from measured rehearsal time.

### 19. Programmatic generation and maintainability

- Produce a valid, editable `.pptx`; preserve text, shapes, charts, tables, and equations as editable objects wherever practical.
- Centralize theme, typography, dimensions, spacing, and animation defaults.
- Separate content, data, layout, and rendering logic where practical.
- Use descriptive names and stable identifiers for slides, objects, assets, functions, and animation stages.
- Preserve source data, equation sources, diagram sources, animation scripts, and generated assets.
- Embed required assets and avoid runtime dependencies on unavailable files.
- Record dependencies, tool versions, commands, and generation instructions.
- Use project-local dependency management; avoid destructive changes or global installations unless authorized.

Candidate tools (select only after checking actual capabilities):

| Tool | Purpose |
|---|---|
| PptxGenJS / python-pptx | Editable slide generation |
| PowerPoint COM / VBA / OOXML | Native animations and specialized Office features |
| Graphviz / Mermaid | Technical diagrams |
| Matplotlib | Scientific plots and trace-driven animations |
| Manim | Mathematical and algorithmic animation |
| LaTeX / OMML | Equation source and rendering |
| FFmpeg | Media encoding and optimization |
| CoppeliaSim / Blender | Simulation and mechanical demonstrations |
| PowerPoint / compatible renderer | Rendering and visual inspection |

Tool availability is not guaranteed. Choose the method appropriate to the host environment, output requirements, and target presentation software. Do not claim a capability solely because a tool is listed here.

### 20. Recommended project structure

```text
presentation/
├── AGENTS.md
├── README.md
├── requirements.txt             # If Python is used
├── package.json                 # If Node.js is used
├── references/
├── data/
├── config/
│   ├── theme.json
│   └── animation_config.json
├── templates/
├── assets/
│   ├── images/
│   ├── icons/
│   ├── diagrams/
│   ├── equations/
│   ├── charts/
│   └── animations/
│       ├── mp4/
│       └── gif/
├── src/
│   ├── presentation/
│   ├── diagrams/
│   ├── equations/
│   └── animations/
├── preview/
├── validation/
│   ├── layout_report.md
│   └── animation_report.md
└── output/
    ├── presentation.pptx
    └── presentation.pdf
```

Adapt this structure to the existing repository; do not restructure unrelated project files. Create only directories and dependency manifests that are actually needed.

### 21. Agent execution workflow

1. Analyze user requirements, audience, duration, target software, and reference materials.
2. Verify evidence, identify missing inputs, and record assumptions.
3. Establish the presentation storyline and slide-by-slide outline.
4. Define theme, layout system, and visual hierarchy.
5. Identify technical diagrams, equations, charts, images, and animation candidates.
6. Prepare storyboards, validate implementation capabilities, and select static fallbacks.
7. Generate or retrieve assets, preserving attribution and source data.
8. Generate the editable presentation, including actual animations and speaker notes where required.
9. Validate technical content, equations, references, and file integrity.
10. Render every slide and inspect individual slides and a complete montage.
11. Test animation/media playback using available tools and inspect intermediate states.
12. Correct identified defects, regenerate, and repeat relevant checks.
13. Export requested deliverables and verify their appearance and accessibility.
14. Report implementation decisions, validation evidence, and unresolved limitations.

### 22. Quality assurance checklist

#### 22.1 Content and evidence

Apply A18 and M1 to slides and speaker notes where applicable.

- [ ] Technical claims, equations, variable definitions, units, and calculations are correct.
- [ ] Diagrams match the actual system or are explicitly labeled as proposed/illustrative.
- [ ] Results correspond to evidence and stated evaluation conditions.
- [ ] Simulation and physical experimental results are clearly distinguished.
- [ ] References and attribution are verified to the extent possible.
- [ ] Conclusions correspond to the objectives and evidence.
- [ ] No unintended placeholders, fabricated data, or incomplete content remain.

#### 22.2 Static visual quality

- [ ] Slide dimensions, typography, color, margins, and footer are consistent.
- [ ] Titles, text, equations, chart labels, and figure captions are readable.
- [ ] Images preserve aspect ratio and adequate resolution.
- [ ] No unintended overlap, clipping, truncation, or out-of-bounds content exists.
- [ ] Diagrams have correct labels, arrows, connectors, and visual hierarchy.
- [ ] Content density is appropriate for oral delivery.
- [ ] Every slide has been rendered and inspected individually and as part of the full deck, or the missing inspection has been disclosed.

#### 22.3 Dynamic visual quality

- [ ] Every slide has been evaluated for animation suitability.
- [ ] Selected dynamic slides include actual motion or a documented fallback.
- [ ] Packet paths, signal directions, robot trajectories, and algorithm steps are technically correct.
- [ ] Trigger order, timing, synchronization, labels, and final states are correct.
- [ ] Intermediate frames have no unintended visual defects.
- [ ] Media assets are embedded and offline playback is supported where required.
- [ ] Actual target slide-show playback has been tested or explicitly marked `NOT TESTED`.
- [ ] Static fallbacks preserve the essential technical explanation.

#### 22.4 File integrity and deliverables

- [ ] The `.pptx` is structurally valid and opens in an available compatible application.
- [ ] Required assets and fonts are available or compatible fallbacks are documented.
- [ ] Editable elements remain editable where required.
- [ ] Internal and external links are checked where possible.
- [ ] The PDF contains the intended static representation, including dynamic-slide fallbacks.
- [ ] Source scripts and generation instructions are available when requested or applicable.
- [ ] All final deliverables exist and are accessible.

### 23. Mandatory visual inspection and defect handling

Successful file generation alone is insufficient. Render all slides to images whenever a compatible renderer is available. Inspect both individual slides at readable resolution and a montage for consistency. Inspect representative animation frames separately. Fix identified defects, re-render changed slides, and repeat relevant checks.

Assign defect severity:

| Severity | Meaning | Action |
|---|---|---|
| P0 | Incorrect technical content, fabricated evidence, unreadable/clipped essential content, broken required output, or broken required animation | Fix before claiming completion |
| P1 | Material readability, alignment, accessibility, consistency, or compatibility issue | Fix or document justified limitation |
| P2 | Minor aesthetic or optional enhancement | Fix when practical |

Use `PASS`, `FAIL`, `NOT TESTED`, or `NOT APPLICABLE` for validation outcomes. Record the tool/environment, evidence, affected slide IDs, and unresolved issues. Never mark a check as passed without appropriate evidence. If rendering or playback is unavailable, state the limitation and do not substitute a static check for a dynamic one.

### 24. Final deliverables

Unless the user requests otherwise, the primary deliverable MUST be `presentation.pptx`. Additional deliverables SHOULD include:

- `presentation.pdf` — static reference version with meaningful animation fallbacks.
- `slide_outline.md` — presentation narrative and slide plan.
- `validation_report.md` or separate layout/animation reports — actual QA results.
- `README.md` — generation, usage, playback, and dependency instructions.
- Source scripts, original and generated assets, and slide previews when applicable.

For a dynamic presentation, document each animated slide's implementation type (native, embedded media, Morph, or staged fallback), presenter controls, playback verification status, and editability limitations. Do not provide an empty or misleading placeholder file in place of a requested artifact.

### 25. Definition of done and final reporting

A presentation is complete only when the requested files exist, the narrative is coherent, technical content is accurate, mandatory rules are satisfied, and no unresolved P0 defects remain. All relevant checks MUST be supported by actual evidence; unavailable checks MUST be disclosed.

The final response MUST identify the delivered files, summarize the design and animation implementation, state which validation checks were actually performed, and disclose assumptions, deviations, blockers, and compatibility limitations. Do not claim full completion if mandatory features are missing or essential validation remains unresolved. Provide usable partial output and precise next steps when necessary.
