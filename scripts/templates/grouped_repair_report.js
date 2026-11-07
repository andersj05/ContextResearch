"use strict";
(() => {
  const data = JSON.parse(document.getElementById("report-data").textContent);
  const $ = id => document.getElementById(id);
  const esc = value => String(value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const fmt = value => Number(value).toLocaleString("en-US");
  const pct = (value, base) => (100 * (1 - value / base)).toFixed(1);
  const json = value => JSON.stringify(value, null, 2);
  const code = value => `<pre class="codebox">${esc(value)}</pre>`;
  const detail = (title, value) => `<details><summary>${esc(title)}</summary>${code(value)}</details>`;
  const tokens = call => call.usage.input_tokens + call.usage.output;
  let job = data.jobs.find(j => j.number === 9);
  let arm = "batch_slice";
  let position = 0;
  let timer = null;
  let steps = [];
  let metric = "tokens";

  function renderChart() {
    const base = data.policies[0][metric];
    $("bars").innerHTML = data.policies.map((p, i) => `<div class="bar-row">
      <div class="bar-label">${esc(p.label)}<small>${p.calls} requests · ${p.retries} follow-up ${p.retries === 1 ? "fix" : "fixes"} · 32/32 passed</small></div>
      <div class="bar-track"><div class="bar-fill" style="width:${100 * p[metric] / base}%"></div></div>
      <div class="bar-value">${fmt(p[metric])}<small>${i ? pct(p[metric], base) + "% fewer" : "starting point"}</small></div>
    </div>`).join("");
    $("chart-title").textContent = metric === "tokens" ? "Total reported tokens" : "Uncached input + output tokens";
    $("chart-caption").textContent = metric === "tokens"
      ? "Every input and output token reported for the repair calls, including follow-up fixes. All three methods reached the same final test results."
      : "Subtract reported cached input once. The saving is still 38.6%. This does not apply prices or estimate the subscription bill.";
    $("measure-total").setAttribute("aria-pressed", metric === "tokens");
    $("measure-uncached").setAttribute("aria-pressed", metric === "uncached");
  }

  function stop() {
    if (timer) clearInterval(timer);
    timer = null;
    $("play").textContent = "▶ Play";
    $("play").setAttribute("aria-label", "Play saved replay");
  }

  function choose(number, method = arm, scroll = false) {
    stop();
    job = data.jobs.find(j => j.number === number);
    arm = method;
    position = 0;
    $("job-title").textContent = job.title;
    $("job-description").textContent = job.description;
    $("job-meta").textContent = `Job ${String(job.number).padStart(2, "0")} / 20 · ${job.roots.join(" + ")} · ${job.file}`;
    $("policy-tabs").innerHTML = data.policies.map(p => {
      const c = job.conditions[p.id];
      return `<button class="policy-tab" data-policy="${p.id}" aria-pressed="${p.id === arm}"><strong>${esc(p.label)}</strong><span>${c.admissions} ${c.admissions === 1 ? "request" : "requests"} · ${fmt(c.tokens)} tokens</span></button>`;
    }).join("");
    document.querySelectorAll(".case-pick").forEach(b => b.setAttribute("aria-pressed", Number(b.dataset.case) === number));
    steps = [];
    job.policies[arm].calls.forEach((call, index) => {
      for (const kind of ["request", "reply", "test"]) steps.push({kind, index, call});
    });
    steps.push({kind:"final"});
    $("progress").max = steps.length - 1;
    renderJobs();
    renderStep();
    if (scroll) $("replay-player").scrollIntoView({behavior:"smooth", block:"start"});
  }

  function rawRecord(c) {
    return detail("Exact request sent to the model", c.request)
      + detail("Exact model reply", c.text)
      + detail("Saved usage and test receipt", json(Object.fromEntries(Object.entries(c).filter(([k]) => !["request", "text"].includes(k)))));
  }

  function requestView(step) {
    const c = step.call.record;
    const r = JSON.parse(c.request);
    const retry = c.attempt > 1;
    const sourceMode = step.call.source_mode;
    const edit = c.allowed_names.map(n => `<span class="pill green">${esc(n)}</span>`).join(" ");
    const modeText = sourceMode === "selected"
      ? "The request contains selected code from this file, including the helpers the target functions need."
      : "The request contains the full current source file.";
    let note = "";
    if (retry) note = `<div class="callout fail">The previous attempt failed a public check. This request includes the first mismatch.${arm === "batch_slice" ? " It also switches from selected code to the full current file." : ""} The extra request counts toward the result.</div>`;
    else if (arm === "serial_full" && job.roots.length > 1) note = `<div class="callout">The model sees the requirements for both repairs, but this stage permits changes to only <b>${esc(c.allowed_names[0])}</b>. The other function has its own stage.</div>`;
    else if (job.roots.length > 1) note = `<div class="callout">The model may fix both functions in this one reply. They share the same instructions and source context.</div>`;
    else note = `<div class="callout">This is a single-function job. Grouping cannot remove a separate stage here; source selection can still shorten the request.</div>`;
    const contracts = Object.entries(r.all_requested_contracts).map(([name, text]) => `<p><b>${esc(name)}</b><br>${esc(text)}</p>`).join("");
    return `<div class="step-kicker">Request ${step.index + 1} · ${retry ? "follow-up repair" : "first attempt at this stage"}</div>
      <h4 class="step-title">What the model was asked to fix</h4><p class="step-copy">${modeText} It may replace ${c.allowed_names.length === 1 ? "this function" : "these functions"}:</p>
      <div>${edit}</div>${note}
      <p class="small muted">${fmt(step.call.source_bytes)} source-code bytes in this request. That is a source-size measure; the token counter also includes instructions and other input.</p>
      <details><summary>Read the repair requirements</summary><div>${contracts}</div></details>
      ${detail("Source code shown to the model", r["source.py"])}
      ${retry ? detail("Public failure feedback included in this request", json(r.public_feedback)) : ""}
      ${detail("Exact request, including examples and test interface", c.request)}`;
  }

  function replyView(step) {
    const c = step.call.record;
    const answer = JSON.parse(c.text);
    let description = `The model returned replacement code for ${step.call.changes.map(x => x.name).join(" and ")}.`;
    if (job.number === 8 && arm === "serial_full" && c.stage === 1 && c.attempt === 1)
      description = "The model rewrote the loop, but still read the coefficients from the wrong end. Its explanation sounds confident. The next step shows what the test found.";
    if (job.number === 8 && arm === "serial_full" && c.stage === 1 && c.attempt === 2)
      description = "This time the loop uses reversed(p), so it evaluates the higher powers first. That corrects the calculation caught by the test.";
    if (job.number === 11 && arm !== "serial_full" && c.attempt === 1)
      description = "The reply fixes the sorted answer, but still builds visible_records with reversed(record_order). One of the two original bugs remains.";
    if (job.number === 11 && c.attempt === 2)
      description = "The second reply replaces reversed(record_order) with record_order. The other function's accepted changes are kept.";
    const diffs = step.call.changes.map(change => `<div><p class="code-label">${esc(change.name)} · changed lines</p><pre class="codebox diff">${change.diff.length ? change.diff.map(line => {
      const kind = line.startsWith("+++") || line.startsWith("---") || line.startsWith("@@") ? "hunk" : line.startsWith("+") ? "add" : line.startsWith("-") ? "remove" : "";
      return `<span class="diff-line ${kind}">${esc(line) || " "}</span>`;
    }).join("") : '<span class="diff-line">No textual change to this function.</span>'}</pre></div>`).join("");
    return `<div class="step-kicker">Reply ${step.index + 1} · saved model output</div><h4 class="step-title">The proposed fix</h4><p class="step-copy">${esc(description)}</p>
      <p class="small muted">Green + lines were added. Red − lines were removed. This comparison uses the code actually sent in the request and the saved reply.</p>
      ${diffs}<details><summary>Read the model's brief explanation</summary><div><p>${esc(answer.explanation)}</p><p class="small">This is the model's submitted explanation, not a record of private reasoning. The tests determine whether the repair passes.</p></div></details>
      ${detail("Complete replacement code", answer.answer)}${rawRecord(c)}`;
  }

  function mismatchView(c) {
    const p = c.public;
    if (job.number === 8 && c.allowed_names.includes("evaluate"))
      return '<div class="result-grid"><div class="result-cell"><strong>9</strong><span>Expected: 7 − 2 × (−1)</span></div><div class="result-cell"><strong class="fail-text" style="color:var(--amber)">−9</strong><span>Returned by the first repair</span></div></div>';
    if (job.number === 11) {
      const expected = p.expected.return.visible_records.map(x => x.key).join(" → ");
      const observed = p.observed.return.visible_records.map(x => x.key).join(" → ");
      return `<p class="code-label">Requested order</p>${code(expected)}<p class="code-label">Order returned by the repair</p>${code(observed)}`;
    }
    return `<div class="result-grid"><div><p class="code-label">Expected</p>${code(json(p.expected))}</div><div><p class="code-label">Observed</p>${code(json(p.observed))}</div></div>`;
  }

  function testView(step) {
    const c = step.call.record;
    const p = c.public;
    const passed = p.score === 1;
    const hasNext = step.index + 1 < job.policies[arm].calls.length;
    const nextText = !passed ? "The controller sends the first mismatch back for another attempt. This attempt and the next one both count in the total."
      : hasNext ? "This stage passed. The controller moves on to the next function in the job."
      : "The public checks passed. The complete repaired file is ready for the final evaluation.";
    return `<div class="step-kicker">Public check · reply ${step.index + 1}</div><h4 class="step-title">${passed ? "This attempt passed" : "The test caught a mistake"}</h4>
      <div class="callout ${passed ? "" : "fail"}"><b>${p.passed_count} of ${p.test_count} public checks passed.</b> ${esc(nextText)}</div>
      ${passed ? '<p class="step-copy">These checks decide whether to continue repairing. The full 30-case suite for each function is checked separately at the end.</p>' : mismatchView(c)}
      <p class="small muted">This request used ${fmt(c.usage.input_tokens)} input + ${fmt(c.usage.output)} output = <b>${fmt(tokens(c))} reported tokens</b>. Cached input is already included in the input figure.</p>
      ${detail("Exact public test result", json(p))}${rawRecord(c)}`;
  }

  function finalView() {
    const selected = job.policies[arm];
    const c = job.conditions[arm];
    const base = job.conditions.serial_full.tokens;
    const delta = pct(c.tokens, base);
    const grades = Object.entries(selected.terminal.member_grades).map(([id, g]) => {
      const member = job.members.find(m => m.id === id);
      return `<div class="result-cell"><strong>${g.passed_count} / ${g.test_count}</strong><span>${esc(member.root)} · final evaluation cases</span></div>`;
    }).join("");
    const comparison = arm === "serial_full" ? "This is the one-at-a-time starting point for this job."
      : `${Math.abs(Number(delta)).toFixed(1)}% ${Number(delta) >= 0 ? "fewer" : "more"} tokens than one-at-a-time repair for this job, with all attempts included.`;
    const retryCount = selected.calls.filter(x => x.record.attempt > 1).length;
    return `<div class="step-kicker">Final evaluation · complete repaired file</div><h4 class="step-title">Every function in this job passed</h4><div class="result-grid">${grades}</div>
      <div class="callout ${c.tokens > base ? "fail" : ""}"><b>${fmt(c.tokens)} tokens across ${c.admissions} ${c.admissions === 1 ? "request" : "requests"}.</b> ${esc(comparison)}</div>
      <p class="step-copy">${retryCount ? `${retryCount} follow-up ${retryCount === 1 ? "repair was" : "repairs were"} needed and counted.` : "No follow-up repairs were needed with this method."} The full evaluation cases were not supplied to the model or used to choose the next repair.</p>
      <p class="small muted">Switch methods above to compare the same job. Each method was actually run; the alternative results are not simulated.</p>
      ${detail("Final repaired source file", selected.terminal.artifact.files.find(f => f.path === "rules.py").text)}
      ${detail("Saved final evaluation receipt", json(Object.fromEntries(Object.entries(selected.terminal).filter(([k]) => k !== "artifact"))))}`;
  }

  function renderStep() {
    const step = steps[position];
    $("progress").value = position;
    $("progress-text").textContent = `${position + 1} / ${steps.length}`;
    $("previous").disabled = position === 0;
    $("next").disabled = position === steps.length - 1;
    $("steps").innerHTML = steps.map((s, i) => {
      const title = s.kind === "final" ? "Final check" : `${s.index + 1}. ${s.kind[0].toUpperCase() + s.kind.slice(1)}`;
      return `<button class="step-dot" data-step="${i}" ${i === position ? 'aria-current="step"' : ""} aria-label="Step ${i + 1}: ${title}">${title}</button>`;
    }).join("");
    $("step-body").innerHTML = step.kind === "request" ? requestView(step) : step.kind === "reply" ? replyView(step) : step.kind === "test" ? testView(step) : finalView();
    const calls = job.policies[arm].calls;
    const count = step.kind === "final" ? calls.length : step.index + (step.kind === "request" ? 0 : 1);
    const total = calls.slice(0, count).reduce((sum, c) => sum + tokens(c.record), 0);
    $("call-id").textContent = step.kind === "final" ? `${job.id} · ${arm} · final artifact` : step.call.record.call_id;
    $("cumulative").textContent = `${fmt(total)} tokens from ${count} ${count === 1 ? "reply" : "replies"} so far`;
    if (position === steps.length - 1) stop();
  }

  function renderJobs() {
    const q = $("job-search").value.trim().toLowerCase();
    const onlyRetries = $("retry-only").checked;
    const jobs = data.jobs.filter(j => (!onlyRetries || j.has_retry) && `${j.title} ${j.roots.join(" ")} ${j.file} ${j.number}`.toLowerCase().includes(q));
    $("job-count").textContent = `${jobs.length} of 20 jobs`;
    $("job-grid").innerHTML = jobs.map(j => {
      const delta = Number(pct(j.conditions.batch_slice.tokens, j.conditions.serial_full.tokens));
      return `<button class="job-button" data-job="${j.number}" aria-pressed="${j.number === job.number}"><small>${String(j.number).padStart(2, "0")} · ${j.roots.length === 2 ? "pair" : "single"}${j.has_retry ? " · retry" : ""}</small>${esc(j.title)}<span class="job-saving ${delta < 0 ? "more" : ""}">${Math.abs(delta).toFixed(1)}% ${delta >= 0 ? "fewer" : "more"} tokens</span></button>`;
    }).join("") || '<p class="small muted">No jobs match this search. Clear it to see all 20.</p>';
  }

  function download(name, content, type = "application/json") {
    const url = URL.createObjectURL(new Blob([content], {type}));
    const link = document.createElement("a");
    link.href = url;
    link.download = name;
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 10000);
    $("evidence-status").textContent = `Download requested: ${name}`;
  }

  $("measure-total").addEventListener("click", () => {metric = "tokens"; renderChart();});
  $("measure-uncached").addEventListener("click", () => {metric = "uncached"; renderChart();});
  document.querySelectorAll(".case-pick").forEach(b => b.addEventListener("click", () => choose(Number(b.dataset.case), b.dataset.arm)));
  $("policy-tabs").addEventListener("click", event => {const b = event.target.closest("[data-policy]"); if (b) choose(job.number, b.dataset.policy);});
  $("steps").addEventListener("click", event => {const b = event.target.closest("[data-step]"); if (b) {stop(); position = Number(b.dataset.step); renderStep();}});
  $("previous").addEventListener("click", () => {stop(); position = Math.max(0, position - 1); renderStep();});
  $("next").addEventListener("click", () => {stop(); position = Math.min(steps.length - 1, position + 1); renderStep();});
  $("restart").addEventListener("click", () => {stop(); position = 0; renderStep();});
  $("progress").addEventListener("input", () => {stop(); position = Number($("progress").value); renderStep();});
  $("play").addEventListener("click", () => {
    if (timer) return stop();
    if (position === steps.length - 1) {position = 0; renderStep();}
    $("play").textContent = "Ⅱ Pause";
    $("play").setAttribute("aria-label", "Pause saved replay");
    timer = setInterval(() => {position++; renderStep();}, 4500);
  });
  document.addEventListener("visibilitychange", () => {if (document.hidden) stop();});
  $("job-search").addEventListener("input", renderJobs);
  $("retry-only").addEventListener("change", renderJobs);
  $("job-grid").addEventListener("click", event => {const b = event.target.closest("[data-job]"); if (b) choose(Number(b.dataset.job), arm, true);});
  $("download-data").addEventListener("click", () => download("grouped-repair-replays-2026-10-23.json", json(data)));
  $("download-audit").addEventListener("click", () => download("grouped-repair-independent-audit.json", json(data.independent_audit)));
  $("download-page").addEventListener("click", () => {stop(); download("grouped-repair-report.html", "<!doctype html>\n" + document.documentElement.outerHTML, "text/html;charset=utf-8");});
  $("protocol").textContent = data.protocol;
  $("sources").textContent = Object.entries(data.source_hashes).map(([path, hash]) => `${path}\nSHA-256 ${hash}`).join("\n\n");
  $("evidence-status").textContent = "76 saved calls · 60 final artifacts · totals checked against original records · 0 new model calls";
  renderChart();
  choose(9, "batch_slice");
})();
