"use strict";

const $ = (query, root = document) => root.querySelector(query);
const main = $("#content");
const state = {runs: [], studies: [], run: null, errors: [], step: 0, timer: null, speed: 2200,
  tab: "tasks", search: "", family: "all", level: "all", outcome: "all", librarySearch: "", category: "all", routeVersion: 0};
const stepNames = ["Task", "Initial answer", "Feedback", "Keep attempt", "Remove attempt", "Compare"];
const categoryNames = {model: "Model study", math: "Mathematical check", offline: "Offline diagnostic", planned: "Prepared study", support: "Infrastructure"};
const escape = value => String(value ?? "").replace(/[&<>"']/g, char => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[char]));
const num = value => new Intl.NumberFormat().format(value ?? 0);
const date = value => new Date(value).toLocaleDateString(undefined, {month: "short", day: "numeric", year: "numeric"});
const statusLabel = value => ({correct: "Correct", incorrect: "Incorrect", invalid: "Invalid format", unknown: "Unknown", pending: "In progress", not_run: "Not run", prepared: "Prepared", running: "Running", completed: "Completed", completed_with_gaps: "Completed with gaps", stopped: "Stopped", fixture: "Synthetic fixture", model: "Model run"}[value] || value);
const badge = value => `<span class="badge ${escape(value)}">${escape(statusLabel(value))}</span>`;
const isMath = run => ["math-v1", "math-batch-v1", "math-repeats-v1"].includes(run.suite);
const isRepeat = run => run.suite === "math-repeats-v1";
const stepStatus = call => call?.status === "received" ? call.grade.status : call?.status || "not_run";
const runURL = id => `#runs/${encodeURIComponent(id)}`;
const taskURL = (run, task) => `${runURL(run)}/task/${encodeURIComponent(task)}`;

async function get(path) {
  const response = await fetch(path, {cache: "no-store"});
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "The local server could not read this result.");
  return data;
}

function toast(text) {
  const element = $("#toast");
  element.textContent = text;
  element.hidden = false;
  window.setTimeout(() => {element.hidden = true;}, 3200);
}

function stopPlayback() {
  if (state.timer) clearInterval(state.timer);
  state.timer = null;
}

function route() {
  try { return (location.hash.slice(1) || "runs").split("/").map(decodeURIComponent); }
  catch { return ["invalid"]; }
}

async function load(showToast = false) {
  try {
    const [runs, studies] = await Promise.all([get("/api/runs"), get("/api/studies")]);
    state.runs = runs.runs;
    state.errors = runs.errors;
    state.studies = studies.studies;
    $("#library-count").textContent = state.studies.length;
    $("#connection").textContent = "Saved results connected";
    await renderRoute();
    if (showToast) toast("Saved results refreshed");
  } catch (error) { showError(error); }
}

function showError(error) {
  stopPlayback();
  $("#connection").textContent = "Connection unavailable";
  main.innerHTML = `<div class="error-box"><h2>Unable to load results</h2><p>${escape(error.message)}</p><p class="small muted spacer-top">Keep the local dashboard server running, then refresh. Your saved experiments are unchanged.</p><button class="button spacer-top" data-action="refresh">Try again</button></div>`;
}

async function renderRoute() {
  const current = ++state.routeVersion;
  const parts = route();
  $("#nav-runs").classList.toggle("active", parts[0] === "runs");
  $("#nav-library").classList.toggle("active", parts[0] === "library");
  $("#location").textContent = parts[0] === "library" ? "Study library" : parts.includes("task") ? "Run replay" : "Runs";
  try {
    if (parts[0] === "library") {
      if (parts[1]) await renderStudy(parts[1], Number(parts[2] || 0), current);
      else renderLibrary();
      return;
    }
    if (parts[0] !== "runs") throw new Error("This dashboard page does not exist.");
    if (!state.runs.length) {
      main.innerHTML = `<div class="page-heading"><div><div class="eyebrow">EXPERIMENTS</div><h1>Runs & replay</h1><p>Inspect a complete task, one decision at a time.</p></div></div><div class="panel empty"><h2>No inspectable runs yet</h2><p>Prepare a run with the experiment CLI. New results appear here automatically.</p><a class="button spacer-top" href="#library">Browse existing studies</a></div>${state.errors.map(e => `<div class="notice spacer-top">${escape(e.id)}: ${escape(e.error)}</div>`).join("")}`;
      return;
    }
    const identity = parts[1] || state.runs[0].id;
    const run = await get(`/api/runs/${encodeURIComponent(identity)}`);
    if (current !== state.routeVersion) return;
    if (state.run && state.run.id !== run.id) {state.search="";state.family="all";state.level="all";state.outcome="all";}
    state.run = run;
    document.title = `${parts[3] ? "Replay" : "Runs"} · Context Lab`;
    if (parts[2] === "task") renderTask(parts[3]);
    else renderRun();
  } catch (error) { if (current === state.routeVersion) showError(error); }
}

function runNotice(run) {
  if (run.evidence_kind === "fixture") return `<div class="notice fixture"><strong>Synthetic walkthrough.</strong> These answers were scripted to test the software. They are not model results and are never pooled with model observations.</div>`;
  if (run.status === "completed_with_gaps") return `<div class="notice"><strong>Completed with missing replies.</strong> ${num(run.analysis.unknown_calls)} admitted outcomes remain unknown. They were never retried; incomplete pairs stay visible in the comparison.</div>`;
  if (run.status === "stopped") {
    const fixture = state.runs.find(r => r.evidence_kind === "fixture");
    return `<div class="notice"><strong>This allocation stopped.</strong> ${num(run.analysis.unknown_calls)} admitted request${run.analysis.unknown_calls === 1 ? " has" : "s have"} no usable reply. Unknowns remain unknown; unsent tasks are marked “Not run.” ${fixture ? `<a href="${runURL(fixture.id)}">Explore the synthetic replay walkthrough →</a>` : ""}</div>`;
  }
  if (run.suite === "math-v1" && run.tasks.length < 24) return `<div class="notice"><strong>Continuation phase.</strong> These ${run.tasks.length} previously unsent tasks belong to the original 24-task cohort. Earlier received and interrupted requests remain in the original phase. <a href="#library/inspectable-math-v1">Read the combined report →</a></div>`;
  if (run.status === "completed" && run.analysis.eligible === 0) return `<div class="notice"><strong>No eligible wrong answers.</strong> The repair comparison is unassessable in this cohort. This does not establish equivalence.</div>`;
  return "";
}

function renderRun() {
  const run = state.run, a = run.analysis;
  const pendingCalls = run.tasks.flatMap(t => Object.values(t.steps)).filter(c => c.status === "pending").length;
  main.innerHTML = `<div class="page-heading"><div><div class="eyebrow">EXPERIMENTS</div><h1>Runs & replay</h1><p>Follow each answer, inspect the feedback, and compare what changed.</p></div><button class="button" data-action="export">↓ Export run</button></div>
    <div class="panel run-bar"><label for="run-select">Experiment</label><select id="run-select">${state.runs.map(r => `<option value="${escape(r.id)}" ${r.id === run.id ? "selected" : ""}>${escape(r.title)}${r.evidence_kind === "fixture" ? " [fixture]" : ""}</option>`).join("")}</select><div class="run-meta">${badge(run.status)}${badge(run.evidence_kind)}<span class="small muted">${date(run.created_utc)}</span></div></div>
    ${runNotice(run)}${state.errors.map(e => `<div class="notice">${escape(e.id)}: ${escape(e.error)}</div>`).join("")}
    <div class="metrics">
      ${metric(isRepeat(run) ? "ORIGINAL FAILED TASKS" : "TASKS IN COHORT", num(isRepeat(run) ? a.unique_tasks : a.tasks), `${new Set(run.tasks.map(t => t.family)).size} problem families${isMath(run) ? " · 3 difficulty levels" : ""}`)}
      ${isRepeat(run) ? metric("REPEATS PER TASK", num(a.repeats), "Same historical failed answer each time") : metric("INITIAL ANSWERS CORRECT", a.initial_known ? `${num(a.initial_correct)} <small>/ ${num(a.initial_known)}</small>` : "—", `${num(a.initial_known)} known · ${num(a.initial_invalid)} invalid`)}
      ${metric("REPAIR COMPARISONS", num(a.eligible), isRepeat(run) ? "Fresh keep/remove pairs · original calls excluded" : "Eligible wrong initial answers")}
      ${metric("RECORDED CALLS", `${num(a.known_calls)} <small>/ ${num(a.admitted_calls)}</small>`, `${num(a.unknown_calls-pendingCalls)} unknown${pendingCalls ? ` · ${num(pendingCalls)} awaiting reply` : ""} · cap ${num(run.max_calls)}`)}
    </div>
    <div class="section-tabs" role="tablist" aria-label="Run views">${[["tasks", "Tasks"], ["protocol", "Protocol"], ["details", "Run details"]].map(([key, label]) => `<button role="tab" aria-selected="${state.tab === key}" class="${state.tab === key ? "active" : ""}" data-tab="${key}">${label}</button>`).join("")}</div>
    <div id="run-content"></div>`;
  renderRunContent();
}

function metric(label, value, note) {
  return `<div class="panel metric"><div class="metric-label">${label}</div><div class="metric-number">${value}</div><div class="metric-note">${escape(note)}</div></div>`;
}

function renderRunContent() {
  const run = state.run, a = run.analysis, target = $("#run-content");
  if (state.tab === "protocol") {
    target.innerHTML = `<div class="panel prose">${markdown(run.protocol)}</div>`;
    return;
  }
  if (state.tab === "details") {
    const bounds = a.remove_minus_keep_bounds;
    const repeated = arm => {
      const valid = run.tasks.filter(t => t.steps.initial.grade?.status === "incorrect" && t.steps[arm].status === "received" && t.steps[arm].grade?.answer != null);
      return `${valid.filter(t => t.steps[arm].grade.answer === t.steps.initial.grade.answer).length}/${valid.length}`;
    };
    target.innerHTML = `<div class="panel"><div class="panel-header"><div><h2>Run provenance</h2><p>Settings and accounting saved with this allocation.</p></div></div><dl class="detail-list">
      ${detail("Run ID", run.id)}${detail("Requested model", `${run.model} · ${run.effort} reasoning`)}${detail("Evidence", run.evidence_kind === "fixture" ? "Synthetic software fixture · zero model calls" : "Model allocation · preserve missing outcomes")}
      ${detail("Task seed", run.seed)}${detail("Provider revision", "Unavailable; not pinned")}${detail("Client", run.client.client_version || "Not used for fixture")}
      ${detail("Recorded input tokens", `${num(a.usage.input_tokens)} total, including ${num(a.usage.cached_input)} cached`)}${detail("Recorded output tokens", `${num(a.usage.output)} total, including ${num(a.usage.reasoning)} reasoning`)}
      ${detail("Usage coverage", run.evidence_kind === "fixture" ? "Synthetic counters only; no model usage" : `${num(a.known_calls)} received calls metered; ${num(a.unknown_calls)} admissions have unmeasured usage`)}
      ${detail("Summed call time", `${a.elapsed_call_seconds.toFixed(2)} seconds`)}${detail("Actual charges", "Unavailable; subscription usage is not API dollars")}
      ${detail("Complete-pair results", `${a.paired.keep_wins} keep wins · ${a.paired.remove_wins} remove wins · ${a.paired.both_correct} both correct · ${a.paired.both_wrong} both wrong · ${a.paired.incomplete} incomplete`)}
      ${detail("Repeated wrong answer", `Keep ${repeated("keep")} · remove ${repeated("remove")} valid received corrections repeat the initial answer`)}
      ${detail("Missing-outcome bounds", bounds ? `${(bounds[0]*100).toFixed(1)} to ${(bounds[1]*100).toFixed(1)} percentage points (remove minus keep); fixed cohort, not confidence intervals` : "Unassessable: no eligible initial failures")}
      ${detail("Source fingerprint", run.source_sha256)}</dl></div><div class="panel prose spacer-top"><h2>Interpretation limits</h2>${run.limitations.map(s => `<p>${escape(s)}</p>`).join("")}</div>`;
    return;
  }
  target.innerHTML = `${comparisonOverview(run)}${difficultyOverview(run)}<section class="panel"><div class="panel-header"><div><h2>${isRepeat(run) ? "Recorded repeats" : "Task results"}</h2><p>Select a ${isRepeat(run) ? "repeat" : "task"} to replay its recorded steps.</p></div><div class="filters"><input id="task-search" type="search" aria-label="Search tasks" placeholder="Search tasks…" value="${escape(state.search)}"><select id="family-filter" aria-label="Filter by family"><option value="all">All families</option>${[...new Set(run.tasks.map(t => t.family))].map(f => `<option value="${f}" ${state.family === f ? "selected" : ""}>${familyName(f)}</option>`).join("")}</select>${isMath(run) ? `<select id="level-filter" aria-label="Filter by difficulty"><option value="all">All levels</option>${["Core","Stretch","Challenge"].map(level => `<option value="${level}" ${state.level === level ? "selected" : ""}>${level}</option>`).join("")}</select>` : ""}<select id="outcome-filter" aria-label="Filter by outcome">${[["all", "All outcomes"], ["incorrect", "Needs repair"], ["correct", "Initially correct"], ["unknown", "Unknown reply"], ["not_run", "Not run"]].map(([v,l]) => `<option value="${v}" ${state.outcome === v ? "selected" : ""}>${l}</option>`).join("")}</select></div></div><div id="task-table"></div></section>`;
  renderTaskTable();
}

function familyName(family) {return {ledger: "Ledger", schedule: "Scheduling", dependencies: "Dependencies", paths: "Lattice paths", subsets: "Modular counting", probability: "Conditional probability", necklaces: "Rotational colorings"}[family] || family;}
function detail(label, value) {return `<dt>${escape(label)}</dt><dd>${escape(value)}</dd>`;}

function comparisonOverview(run) {
  const c = run.analysis.comparison;
  if (!c) return "";
  const pending = ["prepared","running"].includes(run.status);
  const effect = c.remove_minus_keep;
  const lead = pending ? "Collection in progress" : !c.complete_pairs ? "No complete repair pairs" : isRepeat(run) ? "Repeated repairs · compare the families below" :
    c.exact_discordance_p >= .05 ? "No clear advantage in this batch" : effect > 0 ? "Removing the attempt performed better in this batch" : "Keeping the attempt performed better in this batch";
  const points = effect == null ? "—" : `${effect > 0 ? "+" : ""}${(effect*100).toFixed(1)} percentage points`;
  const bounds = run.analysis.remove_minus_keep_bounds;
  return `<section class="panel difficulty-overview"><div class="panel-header"><div><h2>Keep or remove the failed answer?</h2><p>${escape(lead)}${pending ? " · provisional counts" : " · exploratory comparison"}</p></div></div>
    <div class="table-wrap"><table><thead><tr><th>Complete repair pairs</th><th>Keep correct</th><th>Remove correct</th><th>Remove − keep</th></tr></thead><tbody><tr><td><strong>${c.complete_pairs}</strong> of ${c.eligible} eligible</td><td>${c.complete_pairs ? `${c.keep_correct_complete} / ${c.complete_pairs}` : "—"}</td><td>${c.complete_pairs ? `${c.remove_correct_complete} / ${c.complete_pairs}` : "—"}</td><td><strong>${points}</strong></td></tr></tbody></table></div>
    <div class="comparison-summary"><p><strong>${c.wins.keep} keep-only wins</strong> · <strong>${c.wins.remove} remove-only wins</strong> · ${c.wins.both_correct} both correct · ${c.wins.both_wrong} both wrong · ${c.wins.incomplete} incomplete</p>
    <p class="small muted">Both corrections receive the same task and rejection feedback. Keep includes the failed answer and explanation; remove omits them. ${pending ? "Wait for collection to finish before interpreting the contrast." : "This batch does not establish a general advantage or equivalence."}</p>
    <details><summary>How to interpret this comparison</summary><p class="small spacer-top">${isRepeat(run) ? "Six repeats share each original task and failed attempt. No independent-pair p-value is reported. The 14 modular tasks and three rotational tasks were selected after the original batch; these results describe repeatability on those failures." : `Exact discordance test p = ${c.exact_discordance_p == null ? "unavailable" : c.exact_discordance_p.toFixed(4)} from ${c.discordant_pairs} differing pairs. The test assumes independent pairs; these authored problems share templates. A large p-value does not prove equal performance.`}</p><p class="small spacer-top">${bounds ? `Missing-outcome completion bounds: ${(bounds[0]*100).toFixed(1)} to ${(bounds[1]*100).toFixed(1)} percentage points over all ${c.eligible} eligible ${isRepeat(run) ? "repeat pairs" : "failures"}. These are not confidence intervals.` : "No eligible failures yet."} ${isRepeat(run) ? "Historical initial answers and their usage are excluded from new-call totals." : "Unknown initials are outside the conditional repair comparison."}</p><p class="small spacer-top">Repeats of the initial wrong answer: keep ${c.repeated_wrong.keep}/${c.received_repairs.keep}; remove ${c.repeated_wrong.remove}/${c.received_repairs.remove} received corrections. Previous results are separate.</p></details></div></section>`;
}

function difficultyOverview(run) {
  if (!isMath(run)) return "";
  if (isRepeat(run)) return repeatOverview(run);
  const levels = ["Core", "Stretch", "Challenge"];
  const score = tasks => {
    const known = tasks.filter(t => t.steps.initial.status === "received");
    const correct = known.filter(t => t.steps.initial.grade?.correct).length;
    return known.length ? `<strong>${correct} / ${known.length}</strong>${known.length < tasks.length ? ` <span class="muted small">of ${tasks.length} tasks</span>` : ""}` : `<span class="muted">${["stopped","completed","completed_with_gaps"].includes(run.status) ? "No received answer" : "Awaiting results"}</span>`;
  };
  return `<section class="panel difficulty-overview"><div class="panel-header"><div><h2>Accuracy by difficulty</h2><p>Initial answers correct in this phase. Levels are authored, not a measured ability scale.</p></div></div><div class="table-wrap"><table><thead><tr><th>Problem family</th>${levels.map(l => `<th>${l}</th>`).join("")}<th>Total</th></tr></thead><tbody>${[...new Set(run.tasks.map(t => t.family))].map(f => `<tr><td>${familyName(f)}</td>${levels.map(l => `<td>${score(run.tasks.filter(t => t.family === f && t.difficulty === l))}</td>`).join("")}<td>${score(run.tasks.filter(t => t.family === f))}</td></tr>`).join("")}<tr><td><strong>All families</strong></td>${levels.map(l => `<td>${score(run.tasks.filter(t => t.difficulty === l))}</td>`).join("")}<td>${score(run.tasks)}</td></tr></tbody></table></div></section>`;
}

function repeatOverview(run) {
  const a = run.analysis;
  const score = arm => arm.known ? `${arm.correct}/${arm.known} (${(100*arm.correct/arm.known).toFixed(1)}%)${arm.missing ? ` · ${arm.missing} missing` : ""}` : "Awaiting replies";
  const originals = Object.entries(a.by_original_task_id);
  return `<section class="panel difficulty-overview"><div class="panel-header"><div><h2>Do the family differences repeat?</h2><p>New repairs of the same failed attempts. Original one-shot results are shown separately.</p></div></div>
    <div class="table-wrap"><table><thead><tr><th>Task family</th><th>Original tasks</th><th>Original keep / remove</th><th>New keep correct</th><th>New remove correct</th></tr></thead><tbody>${Object.entries(a.by_family).map(([family,row]) => `<tr><td>${familyName(family)}</td><td>${row.unique_tasks}</td><td>${row.original_repairs.keep}/${row.unique_tasks} · ${row.original_repairs.remove}/${row.unique_tasks}</td><td>${score(row.arms.keep)}</td><td>${score(row.arms.remove)}</td></tr>`).join("")}</tbody></table></div>
    <div class="comparison-summary"><p class="small muted">Each task has six paired repeats. Historical initials are reused context, not new model responses. There are only three original rotational-coloring failures.</p>
    <details><summary>Results for each original task</summary><div class="table-wrap spacer-top"><table><thead><tr><th>Original task</th><th>Original keep / remove</th><th>New keep</th><th>New remove</th></tr></thead><tbody>${originals.map(([identity,row]) => `<tr><td><a href="${taskURL(run.id,`${identity}-R01`)}">${escape(identity)}</a></td><td>${row.original_repairs.keep ? "Correct" : "Wrong"} / ${row.original_repairs.remove ? "Correct" : "Wrong"}</td><td>${score(row.arms.keep)}</td><td>${score(row.arms.remove)}</td></tr>`).join("")}</tbody></table></div></details>
    <details class="spacer-top"><summary>Results by repeat round</summary><div class="table-wrap spacer-top"><table><thead><tr><th>Round</th><th>Keep correct</th><th>Remove correct</th><th>Complete pairs</th></tr></thead><tbody>${Object.entries(a.by_repetition).map(([round,row]) => `<tr><td>${round}</td><td>${score(row.arms.keep)}</td><td>${score(row.arms.remove)}</td><td>${row.complete_pairs}/${row.eligible}</td></tr>`).join("")}</tbody></table></div></details></div></section>`;
}

function renderTaskTable() {
  const rows = state.run.tasks.filter(t => (state.family === "all" || t.family === state.family) &&
    (state.level === "all" || t.difficulty === state.level) &&
    (state.outcome === "all" || stepStatus(t.steps.initial) === state.outcome) &&
    `${t.title} ${t.id} ${t.prompt}`.toLowerCase().includes(state.search.toLowerCase()));
  $("#task-table").innerHTML = rows.length ? `<div class="table-wrap"><table><thead><tr><th>Task</th><th>${isRepeat(state.run) ? "Historical initial" : "Initial answer"}</th><th>Keep attempt</th><th>Remove attempt</th><th><span class="small">Replay</span></th></tr></thead><tbody>${rows.map(t => `<tr><td><a class="task-link" href="${taskURL(state.run.id,t.id)}"><strong>${escape(t.title)}</strong><div class="subline">${escape(t.id)} · ${familyName(t.family)}</div></a></td><td>${badge(stepStatus(t.steps.initial))}</td><td>${badge(stepStatus(t.steps.keep))}</td><td>${badge(stepStatus(t.steps.remove))}</td><td><a class="button small" href="${taskURL(state.run.id,t.id)}" aria-label="Replay ${escape(t.title)}">View →</a></td></tr>`).join("")}</tbody></table></div><div class="table-footer">${rows.length} of ${state.run.tasks.length} ${isRepeat(state.run) ? "repeat pairs · Each reuses the original failed answer." : "tasks · Repair is scheduled only after a valid wrong initial answer."}</div>` : `<div class="empty"><h2>No matching tasks</h2><p>Try a different search or filter.</p><button class="button spacer-top" data-action="clear-filters">Clear filters</button></div>`;
}

function currentTask() {return state.run?.tasks.find(t => t.id === route()[3]);}

function renderTask(identity) {
  const run = state.run, task = run.tasks.find(t => t.id === identity);
  if (!task) throw new Error("This task does not exist in the selected run.");
  const index = run.tasks.indexOf(task);
  main.innerHTML = `<a class="back" href="${runURL(run.id)}">← All task results</a><div class="page-heading"><div><div class="eyebrow">RECORDED REPLAY · ${index+1} OF ${run.tasks.length}</div><h1>${escape(task.title)}</h1><p>${escape(run.model)} · ${escape(run.effort)} reasoning · ${run.evidence_kind === "fixture" ? "Synthetic walkthrough" : "One correction per condition"}</p></div><div class="button-row">${index > 0 ? `<a class="button" href="${taskURL(run.id,run.tasks[index-1].id)}">← Previous task</a>` : ""}${index+1 < run.tasks.length ? `<a class="button" href="${taskURL(run.id,run.tasks[index+1].id)}">Next task →</a>` : ""}</div></div>${run.evidence_kind === "fixture" ? runNotice(run) : ""}
    <div class="inspector-grid"><section class="panel problem"><div class="label">THE COMPLETE TASK</div><h2 class="spacer-top">${familyName(task.family)}</h2><pre class="problem-text">${escape(task.prompt)}</pre><div class="problem-foot">The complete task stays identical in both repair conditions. The evaluator answer below is never sent to the model.</div></section>
    <section><div class="panel replay"><div class="step-track">${stepNames.map((name,i) => `${i ? '<span class="step-connector"></span>' : ""}<button class="step-dot" data-step="${i}" aria-label="Step ${i+1}: ${name}" title="${name}">${i+1}</button>`).join("")}<span id="step-count" class="step-count"></span></div><div id="replay-body" class="replay-body" aria-live="polite"></div><div class="play-controls"><div class="button-row"><button id="previous-step" class="button small" data-action="prev-step" aria-label="Previous replay step">←</button><button id="play" class="button primary small" data-action="play">▶ Play replay</button><button id="next-step" class="button small" data-action="next-step" aria-label="Next replay step">→</button></div><label class="small muted">Speed <select id="replay-speed" aria-label="Replay speed"><option value="3600" ${state.speed===3600?"selected":""}>Slow</option><option value="2200" ${state.speed===2200?"selected":""}>Normal</option><option value="1000" ${state.speed===1000?"selected":""}>Fast</option></select></label></div></div><p class="keyboard-note">← → Step through · Space to play/pause · Playback uses saved records</p></section>
    <section class="panel evidence wide"><details><summary>Inspect the exact model inputs and saved replies</summary><p class="small muted spacer-top">Model explanations are brief self-reports, not private internal reasoning. No other arm or evaluator answer was supplied.</p><label class="small">Recorded call <select id="evidence-stage"><option value="initial">Initial answer</option><option value="keep">Keep attempt</option><option value="remove">Remove attempt</option></select></label><div id="evidence-content"></div></details><details class="evaluator"><summary>Evaluator answer and verification receipt · withheld from the model</summary><div class="answer"><div class="label">EXPECTED ANSWER</div><div class="answer-value">${escape(task.expected)}</div></div><ol>${task.checks.map(c => `<li>${escape(c)}</li>`).join("")}</ol></details></section></div>`;
  renderStep();
  renderEvidence("initial");
}

function renderStep() {
  const task = currentTask();
  if (!task || !$("#replay-body")) return;
  const step = state.step;
  document.querySelectorAll("[data-step]").forEach((el,i) => {el.classList.toggle("active", i===step); el.classList.toggle("visited", i<step); el.setAttribute("aria-current", i===step ? "step" : "false");});
  $("#step-count").textContent = `${step+1} / 6`;
  $("#previous-step").disabled = step === 0;
  $("#next-step").disabled = step === 5;
  $("#play").textContent = state.timer ? "Ⅱ Pause" : step === 5 ? "↺ Replay again" : "▶ Play replay";
  let body = "";
  if (step === 0) body = `<div class="label">01 · STARTING POINT</div><div class="replay-title"><h2>One task. The same facts.</h2></div><p class="explanation">The model receives the complete problem shown on the left and returns an answer with a short explanation.</p><div class="answer"><div class="label">RESPONSE FORMAT</div><pre class="small">${escape('{"answer": "…", "explanation": "…"}')}</pre></div><p class="small muted">If the answer is valid but wrong, the run branches into two isolated correction attempts. Each gets one chance.</p>`;
  if (step === 0 && isRepeat(state.run)) body = `<div class="label">01 · REPEATED REPAIR</div><div class="replay-title"><h2>The same task and failed attempt.</h2></div><p class="explanation">This is repeat ${task.repetition} of six fresh keep/remove pairs for ${escape(task.original_task_id)}. The next step shows the historical failed answer from the original batch; it was not generated again.</p><p class="small muted">Both corrections receive the same task and rejection feedback. Neither sees another repeat or the other correction.</p>`;
  if (step === 1) body = `<div class="label">02 · ${task.steps.initial.historical ? "HISTORICAL INITIAL ATTEMPT" : "SHARED INITIAL ATTEMPT"}</div>${callContent(task.steps.initial, task.steps.initial.historical ? "The original failed answer" : "The initial answer", task, "initial")}`;
  if (step === 2) body = `<div class="label">03 · SHARED FEEDBACK</div><div class="replay-title"><h2>What the checker returned</h2></div>${task.steps.initial.grade?.status === "incorrect" ? `<div class="feedback">${escape(JSON.parse(task.steps.keep.request || task.steps.remove.request || '{"feedback":"The exact checker rejected the answer. Recheck the rules and return one corrected answer."}').feedback)}</div><p class="explanation spacer-top">Both conditions receive this exact feedback and the full original task. The expected answer is withheld.</p>` : `<div class="empty"><h2>No repair feedback issued</h2><p>${task.steps.initial.grade?.correct ? "The initial answer passed, so no repair was scheduled." : "There is no eligible recorded wrong answer to correct."}</p></div>`}`;
  if (step === 3 || step === 4) {
    const arm = step === 3 ? "keep" : "remove";
    body = `<div class="label">0${step+1} · ${arm === "keep" ? "FAILED ATTEMPT RETAINED" : "FAILED ATTEMPT REMOVED"}</div>${callContent(task.steps[arm], arm === "keep" ? "Keep attempt" : "Remove attempt", task, arm)}<div class="diff-line ${arm === "remove" ? "changed" : ""}">${arm === "keep" ? "Context includes the initial answer and its explanation." : "Context omits the initial answer and its explanation."} All task facts and failure feedback remain available.</div>`;
  }
  if (step === 5) body = `<div class="label">06 · OUTCOME COMPARISON</div><div class="replay-title"><h2>What changed?</h2></div><div class="comparison">${["keep", "remove"].map(arm => `<div class="panel"><div class="comparison-heading"><h3>${arm === "keep" ? "Keep" : "Remove"}</h3>${badge(stepStatus(task.steps[arm]))}</div>${compactAnswer(task.steps[arm])}</div>`).join("")}</div><p class="comparison-note">${comparisonText(task)}</p>${task.steps.initial.grade?.answer ? `<div class="diff-line">Initial answer: <strong>${escape(task.steps.initial.grade.answer)}</strong></div>` : ""}`;
  $("#replay-body").innerHTML = body;
}

function callContent(call, heading, task, stage) {
  const top = `<div class="replay-title"><h2>${heading}</h2>${badge(stepStatus(call))}</div>`;
  if (call.status !== "received") {
    const message = call.status === "unknown" ? "The provider did not return a usable answer. This admission is preserved as unknown and will not be retried." : call.status === "pending" ? "The request was admitted; no reply has been saved yet. An interrupted admission remains unresolved." : stage !== "initial" && task.steps.initial.grade?.correct ? "The initial answer passed. No correction was scheduled." : "No model call was made for this step.";
    return `${top}<p class="explanation">${message}</p>${call.error?.reason_code ? `<div class="call-meta">Recorded reason: ${escape(call.error.reason_code)}</div>` : ""}`;
  }
  return `${top}<div class="answer"><div class="label">ANSWER</div><div class="answer-value">${escape(call.grade.answer ?? "Invalid response")}</div></div><div class="label">MODEL'S BRIEF EXPLANATION</div><p class="explanation spacer-top">${escape(call.grade.explanation || call.grade.detail || "No valid explanation recorded.")}</p><div class="call-meta">${call.historical ? "Historical response from the original batch · reused context · no new call or charge" : `<span>${Number(call.elapsed_seconds).toFixed(2)} s</span><span>${num(call.usage?.input_tokens)} input tokens</span><span>${num(call.usage?.output)} output tokens</span>`}</div>`;
}

function compactAnswer(call) {
  if (call.status !== "received") return `<p class="small muted">${call.status === "unknown" ? "Reply unavailable" : "No recorded answer"}</p>`;
  return `<div class="answer-value">${escape(call.grade.answer ?? "—")}</div><p class="explanation spacer-top">${escape(call.grade.explanation || call.grade.detail)}</p>`;
}

function comparisonText(task) {
  const k = task.steps.keep, r = task.steps.remove;
  if (k.status !== "received" || r.status !== "received") return "A complete paired comparison is unavailable. Missing answers are not scored as failures.";
  if (k.grade.correct && r.grade.correct) return "Both corrections are correct on this task. One observed tie does not establish equivalence.";
  if (!k.grade.correct && !r.grade.correct) return "Neither correction is correct on this task.";
  return `${k.grade.correct ? "Keeping" : "Removing"} the failed attempt produced the correct answer in this recorded pair. This single task does not establish a general effect.`;
}

function renderEvidence(stage) {
  const call = currentTask()?.steps[stage];
  if (!call || !$("#evidence-content")) return;
  $("#evidence-content").innerHTML = call.request ? `<div class="label spacer-top">EXACT ACTOR REQUEST</div><pre>${escape(JSON.stringify(JSON.parse(call.request), null, 2))}</pre><div class="label spacer-top">SAVED RESPONSE</div><pre>${escape(call.text ?? "No usable response received.")}</pre>` : `<p class="small muted spacer-top">No request was recorded for this step.</p>`;
}

function advance(delta) {
  state.step = Math.max(0, Math.min(5, state.step + delta));
  if (state.step === 5) stopPlayback();
  renderStep();
}

function togglePlay() {
  if (state.timer) stopPlayback();
  else {
    if (state.step === 5) state.step = 0;
    state.timer = setInterval(() => advance(1), state.speed);
  }
  renderStep();
}

function renderLibrary() {
  document.title = "Study library · Context Lab";
  main.innerHTML = `<div class="page-heading"><div><div class="eyebrow">RESEARCH ARCHIVE</div><h1>Study library</h1><p>All ${state.studies.length} registered studies, including negative results, interrupted runs, and unperformed plans.</p></div></div><div class="library-toolbar"><div class="filters"><input id="library-search" type="search" placeholder="Search studies, findings, or dates…" aria-label="Search studies" value="${escape(state.librarySearch)}"><select id="category-filter" aria-label="Filter study category"><option value="all">All study types</option>${Object.entries(categoryNames).map(([key,label]) => `<option value="${key}" ${state.category===key?"selected":""}>${label}</option>`).join("")}</select></div><span id="study-count" class="small muted"></span></div><div id="study-list" class="study-list"></div>`;
  renderStudyList();
}

function renderStudyList() {
  const rows = state.studies.filter(s => (state.category === "all" || s.category === state.category) && `${s.title} ${s.summary} ${s.as_of} ${s.study_id}`.toLowerCase().includes(state.librarySearch.toLowerCase())).sort((a,b) => b.as_of.localeCompare(a.as_of));
  $("#study-count").textContent = `${rows.length} studies`;
  $("#study-list").innerHTML = rows.length ? rows.map(s => `<article class="panel study-card"><div><div class="study-topline"><span>${escape(categoryNames[s.category])}</span><span>·</span><span>${escape(s.as_of)}</span>${badge(s.status)}</div><h2>${escape(s.title)}</h2><p>${escape(s.summary)}</p></div><a class="button" href="#library/${encodeURIComponent(s.study_id)}">Read study →</a></article>`).join("") : `<div class="panel empty"><h2>No matching studies</h2><p>Try another phrase or category.</p></div>`;
}

async function renderStudy(identity, index, version) {
  const study = state.studies.find(s => s.study_id === identity);
  if (!study) throw new Error("This study is not in the registry.");
  const report = await get(`/api/studies/${encodeURIComponent(identity)}/${index}`);
  if (version !== state.routeVersion) return;
  main.innerHTML = `<a class="back" href="#library">← Study library</a><div class="page-heading"><div><div class="eyebrow">${escape(categoryNames[study.category])} · ${escape(study.as_of)}</div><h1>${escape(study.title)}</h1></div>${badge(study.status)}</div><div class="notice"><strong>Scope.</strong> ${escape(study.limitations)}</div><section class="panel"><div class="report-header"><h2>Saved report</h2><select id="report-select" aria-label="Choose study document" data-study="${escape(identity)}">${report.documents.map((p,i) => `<option value="${i}" ${i===index?"selected":""}>${escape(p.split("/").slice(-2).join("/"))}</option>`).join("")}</select></div><div class="prose">${markdown(report.text)}</div><div class="report-path">Source: ${escape(report.path)} · Read-only original document</div></section>`;
}

function markdown(text) {
  // Escape first; reports and model text can never become executable markup.
  const lines = text.split(/\r?\n/), html = [];
  let paragraph = [], code = [], inCode = false;
  const inline = line => escape(line).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>").replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\[([^\]]+)\]\([^)]+\)/g, "$1");
  const flush = () => {if (paragraph.length) html.push(`<p>${inline(paragraph.join(" "))}</p>`); paragraph=[];};
  for (let i=0; i<lines.length; i++) {
    const line=lines[i];
    if (line.startsWith("```")) {flush(); if (inCode) {html.push(`<pre>${escape(code.join("\n"))}</pre>`);code=[];} inCode=!inCode;continue;}
    if (inCode) {code.push(line);continue;}
    if (line.trim().startsWith("|") && /^\s*\|?\s*:?-+/.test(lines[i+1] || "")) {
      flush();
      const cells = row => row.trim().replace(/^\||\|$/g, "").split("|").map(c => c.trim());
      const headings=cells(line), rows=[];
      i+=2;
      while (i<lines.length && lines[i].trim().startsWith("|")) {rows.push(cells(lines[i]));i++;}
      i--;
      html.push(`<div class="table-wrap"><table><thead><tr>${headings.map(c=>`<th>${inline(c)}</th>`).join("")}</tr></thead><tbody>${rows.map(row=>`<tr>${row.map(c=>`<td>${inline(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`);
      continue;
    }
    const heading = /^(#{1,3})\s+(.+)$/.exec(line);
    if (heading) {flush();html.push(`<h${heading[1].length}>${inline(heading[2])}</h${heading[1].length}>`);}
    else if (!line.trim()) flush();
    else paragraph.push(line);
  }
  flush();
  if (code.length) html.push(`<pre>${escape(code.join("\n"))}</pre>`);
  return html.join("");
}

document.addEventListener("click", event => {
  if (event.target.closest(".skip-link")) {event.preventDefault();main.focus();return;}
  const button = event.target.closest("[data-action], [data-step], [data-tab]");
  if (!button) return;
  if (button.dataset.step !== undefined) {stopPlayback();state.step=Number(button.dataset.step);renderStep();return;}
  if (button.dataset.tab) {state.tab=button.dataset.tab;renderRun();return;}
  const action = button.dataset.action;
  if (action === "refresh") load(true);
  if (action === "prev-step") {stopPlayback();advance(-1);}
  if (action === "next-step") {stopPlayback();advance(1);}
  if (action === "play") togglePlay();
  if (action === "clear-filters") {state.search="";state.family="all";state.level="all";state.outcome="all";renderRunContent();}
  if (action === "export") {
    const url=URL.createObjectURL(new Blob([JSON.stringify(state.run,null,2)],{type:"application/json"}));
    const anchor=document.createElement("a");anchor.href=url;anchor.download=state.run.id+".json";anchor.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  }
});
document.addEventListener("input", event => {
  if (event.target.id === "task-search") {state.search=event.target.value;renderTaskTable();}
  if (event.target.id === "library-search") {state.librarySearch=event.target.value;renderStudyList();}
});
document.addEventListener("change", event => {
  const {id,value}=event.target;
  if (id === "run-select") {state.tab="tasks";state.search="";state.family="all";state.level="all";state.outcome="all";location.hash=runURL(value);}
  if (id === "level-filter") {state.level=value;renderTaskTable();}
  if (id === "family-filter") {state.family=value;renderTaskTable();}
  if (id === "outcome-filter") {state.outcome=value;renderTaskTable();}
  if (id === "category-filter") {state.category=value;renderStudyList();}
  if (id === "evidence-stage") renderEvidence(value);
  if (id === "replay-speed") {const playing=!!state.timer;stopPlayback();state.speed=Number(value);if(playing)togglePlay();}
  if (id === "report-select") location.hash=`#library/${encodeURIComponent(event.target.dataset.study)}/${value}`;
});
document.addEventListener("keydown", event => {
  if (!currentTask() || ["INPUT","SELECT","TEXTAREA","BUTTON","A","SUMMARY"].includes(document.activeElement?.tagName)) return;
  if (event.key === "ArrowRight" || event.key === "ArrowLeft") {event.preventDefault();stopPlayback();advance(event.key === "ArrowRight" ? 1 : -1);}
  if (event.code === "Space") {event.preventDefault();togglePlay();}
});
$("#refresh").addEventListener("click",()=>load(true));
window.addEventListener("hashchange",async()=>{stopPlayback();state.step=0;await renderRoute();window.scrollTo(0,0);});
setInterval(()=>{
  const parts = route();
  if (state.run?.status === "running" && parts[0] === "runs" && !parts.includes("task") &&
      !["INPUT", "SELECT"].includes(document.activeElement?.tagName) && !document.hidden) load();
},5000);
load();
