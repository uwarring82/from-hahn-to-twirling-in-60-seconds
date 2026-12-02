"use strict";

const measurements = {
  field_mT: [
    "Field magnitude",
    "Resolve microwave Zeeman intervals and record the field axis.",
  ],
  bdx_polarisation: [
    "BDx polarisation",
    "Scan depumping versus pulse duration and frequency at low intensity. Interleave direct, shelved and probe-off shots.",
  ],
  red_polarisation: [
    "Red polarisation",
    "Scan red depumping versus duration and frequency. Resolve both decay products and add an independent preparation.",
  ],
  bdx_detuning_MHz: [
    "BDx optical detuning",
    "Scan the D2 cycling reference at the operating field.",
  ],
  red_detuning_MHz: [
    "Red optical detuning",
    "Scan the selected D1 transition from r at the operating field.",
  ],
  bdx_reference_probability: [
    "BDx pulse fluence",
    "Measure the weak scattering slope or calibrated optical Rabi rate and pulse envelope.",
  ],
  red_reference_probability: [
    "Red pulse fluence",
    "Independently measure the red exposure and test its linear range.",
  ],
  bright_counts: [
    "State-dependent readout",
    "Record bright counts and trials for prepared states at the final threshold and window.",
  ],
  bdx_cycle_ms: [
    "BDx cycle time",
    "Time the full preparation, probe, mapping and readout sequence.",
  ],
  red_cycle_ms: [
    "Red cycle time",
    "Time the full red sequence, including control and dead time.",
  ],
};
const byId = (id) => document.getElementById(id);
let current;
const finite = (n) => typeof n === "number" && Number.isFinite(n);

function row(body, cells) {
  const tr = body.insertRow();
  for (const cell of cells) tr.insertCell().textContent = cell;
  return tr;
}

function validate(data) {
  if (
    !["mg25-populations/v1", "mg25-populations/v2"].includes(data?.format) ||
    typeof data?.profile?.experiment !== "string"
  )
    throw Error("Open a population result produced by mg25_benchmark.py.");
  for (const key of Object.keys(measurements)) {
    if (
      !["measured", "assumed", "missing"].includes(data.calibration?.[key]) ||
      data.profile.inputs?.[key]?.status !== data.calibration[key]
    )
      throw Error("Incomplete calibration record.");
  }
  for (const beam of ["bdx", "red"]) {
    const fractions = data.profile.inputs?.[beam + "_polarisation"]?.value;
    if (
      !Array.isArray(fractions) ||
      fractions.length !== 3 ||
      !fractions.every(finite)
    )
      throw Error("Invalid polarisation record.");
    for (const mix of ["profile", "pure", "pi_1pct", "minus_1pct"]) {
      for (const state of ["b", "r"]) {
        const s = data.beams?.[beam]?.[mix]?.[state];
        if (
          !s ||
          ![s.leave_initial, s.to_other_F].every(finite) ||
          (data.format.endsWith("/v2") ? ![s.mean_photons, s.p_any].every(finite) : !finite(s.emission)) ||
          !Array.isArray(s.missing_readout) ||
          !s.missing_readout.every((k) => typeof k === "string") ||
          !Array.isArray(s.bright_bounds) ||
          s.bright_bounds.length !== 2 ||
          !s.bright_bounds.every(finite)
        )
          throw Error("Incomplete population predictions.");
        if (data.format.endsWith("/v2")) {
          for (const unit of ["per_mT", "per_MHz"]) {
            const slopes = s.sensitivity?.[unit];
            if (!slopes || ![slopes.leave_initial, slopes.to_other_F].every(finite))
              throw Error("Invalid loss sensitivities.");
          }
        }
      }
    }
  }
  const budget = data.five_se_forecast_prepared_r;
  if (
    !budget ||
    ![budget.shots_per_beam, budget.total_seconds].every(
      (n) => n === null || finite(n),
    )
  )
    throw Error("Invalid shot forecast.");
  for (const s of Object.values(data.mixture_by_setting || {})) {
    if (
      !s ||
      (s.bdx_fraction !== null && !finite(s.fraction_se)) ||
      typeof s.status !== "string" ||
      ![s.bdx_fraction, s.fraction_se].every((n) => n === null || finite(n))
    )
      throw Error("Invalid mixture fit.");
  }
  if (data.format.endsWith("/v2")) {
    for (const beam of ["bdx", "red"]) {
      if (!Array.isArray(data.calibration_scan?.[beam])) throw Error("Missing calibration scan.");
      for (const r of data.calibration_scan[beam]) {
        if (![r.fluence_scale, r.mean_photons, r.to_other_F].every(finite) || !r.readouts?.direct)
          throw Error("Invalid depumping scan.");
        for (const f of Object.values(r.readouts)) {
          if (!f || !(f.shots_per_arm === null || finite(f.shots_per_arm)) ||
              !(f.seconds_per_arm === null || (Array.isArray(f.seconds_per_arm) && f.seconds_per_arm.every(finite))))
            throw Error("Invalid calibration shot forecast.");
        }
      }
    }
  }
  return data;
}

function percent(v) {
  return v === 0
    ? "0%"
    : (100 * v)
        .toPrecision(2)
        .replace(/(\.\d*?[1-9])0+(?=e|$)|\.0+(?=e|$)/g, "$1") + "%";
}

const two = (x) => Number(x.toPrecision(2)).toString();
const approxShots = (n) => Number(n.toPrecision(2)).toLocaleString("en-US");

function render() {
  if (!current) return;
  const beam = byId("beam").value,
    mix = byId("mix").value;
  const fractions = {
    profile: current.effective_polarisation?.[beam] || current.profile.inputs[beam + "_polarisation"].value,
    pure: [1, 0, 0],
    pi_1pct: [0.99, 0.01, 0],
    minus_1pct: [0.99, 0, 0.01],
  }[mix];
  const exposure = finite(current.matched_event_probability) ? "First-event probability matched to " + percent(current.matched_event_probability) : finite(current.matched_mean_emission)
    ? "Mean emission matched to " +
      percent(current.matched_mean_emission) +
      " on the profile"
    : "Profile fluence";
  byId("status").textContent =
    current.profile.experiment +
    " · " +
    (current.solver || "legacy linear") + " · " + exposure +
    " · " +
    fractions
      .map((p, i) => percent(p) + " " + ["σ⁺", "π", "σ⁻"][i])
      .join(" / ");
  const predictions = byId("predictions").tBodies[0];
  predictions.replaceChildren();
  for (const state of ["b", "r"]) {
    const s = current.beams[beam][mix][state];
    const [lo, hi] = s.bright_bounds;
    row(predictions, [
      state === "b" ? "b  |3,+3⟩" : "r  |2,+2⟩",
      two(s.mean_photons ?? s.emission),
      percent(s.p_any ?? -Math.expm1(-s.emission)),
      percent(s.leave_initial),
      percent(s.to_other_F),
      hi > lo ? percent(lo) + " to " + percent(hi) : percent(lo),
    ]);
  }
  const hfs = current.profile.excited_hfs_MHz;
  byId("constants").textContent = hfs?.value
    ? "Excited-state constants from the profile · " + hfs.source
    : "Using the historical excited-state constants. In the example, the Hao values raise short-pulse BDx transfer into F = 2 by about 11–12%. See Methods & units for the source comparison.";
  const interval = current.d2_interval_check;
  if (interval && finite(interval.predicted_MHz)) {
    byId("constants").textContent += " At " + interval.field_mT + " mT, the predicted D2 π line is " +
      interval.predicted_MHz.toFixed(1) + " MHz relative to the σ⁺ cycling line." +
      (finite(interval.measured_minus_predicted_MHz)
        ? " Measured minus predicted: " + interval.measured_minus_predicted_MHz.toFixed(1) + " MHz." : "");
  }
  const sensed = current.beams[beam][mix];
  byId("sensitivity").textContent = ["b", "r"].filter(k => sensed[k].sensitivity).map(k => {
    const d = sensed[k].sensitivity;
    return k + " · state-loss slope " + two(d.per_mT.leave_initial) + " /mT, " + two(d.per_MHz.leave_initial) + " /MHz"
      + " · manifold-transfer slope " + two(d.per_mT.to_other_F) + " /mT, " + two(d.per_MHz.to_other_F) + " /MHz";
  }).join(". ") + (current.warnings?.length ? ". " + current.warnings.join(". ") : "");
  const scan = byId("scan").tBodies[0];
  scan.replaceChildren();
  const names = {direct: "Direct", shelved_ideal_swap: "Ideal b ↔ r swap", shelved_profile_response: "Shelved profile response"};
  for (const r of current.calibration_scan?.[beam] || []) {
    for (const [mode, f] of Object.entries(r.readouts)) {
      row(scan, [two(r.fluence_scale), two(r.mean_photons), percent(r.to_other_F), names[mode] || mode,
                 f.shots_per_arm === null ? "Unresolved" : "≈ " + approxShots(f.shots_per_arm),
                 f.seconds_per_arm === null ? "Measure cycle" : f.seconds_per_arm.map(two).join(" / ") + " s"]);
    }
  }
  if (!scan.rows.length) row(scan, ["Recalculate this archived profile to forecast depumping."]);
  const budget = current.five_se_forecast_prepared_r;
  byId("budget").textContent =
    budget.shots_per_beam === null
      ? "Profile shot forecast unavailable: check readout coverage and template separation."
      : "At the profile settings, the prepared-r difference reaches five expected standard errors at " +
        "about " + approxShots(budget.shots_per_beam) +
        " shots per beam" +
        (budget.total_seconds === null
          ? " (cycle time missing)."
          : " (" +
            two(budget.total_seconds) +
            " s total, before calibration).");
  byId("fit").textContent = Object.entries(current.mixture_by_setting || {})
    .map(
      ([setting, s]) =>
        setting +
        " · Fitted BDx exposure fraction: " +
        (s.bdx_fraction === null
          ? s.status
          : s.bdx_fraction.toPrecision(2) +
            " ± " +
            s.fraction_se.toPrecision(2) +
            " (one standard error, " +
            s.status +
            ")"),
    )
    .join(" / ");
  const body = byId("calibrations").tBodies[0];
  body.replaceChildren();
  const methods = {...measurements, d2_pi_interval_MHz: ["D2 π-to-cycling interval",
    "Prepare b and interleave a π depumping scan with a σ⁺ cycling reference. Fit both at the recorded field."]};
  for (const k of Object.keys(current.calibration)) {
    const [label, method] = methods[k] || [k.replace("sequence.", "").replaceAll("_", " "),
      k.startsWith("sequence.") ? current.profile.sequence.kind + " sequence calibration" : "Session calibration"];
    const status = current.calibration[k];
    const gaps =
      k === "bright_counts"
        ? [
            ...new Set(
              Object.values(current.beams[beam][mix]).flatMap(
                (s) => s.missing_readout,
              ),
            ),
          ]
        : [];
    const cells = row(body, [
      label,
      gaps.length ? status + " · incomplete" : status,
      method +
        (gaps.length ? " Missing state counts: " + gaps.join(" / ") + "." : ""),
    ]).cells;
    cells[1].className = status;
    const input = current.profile.inputs[k] || current.profile[k] ||
      current.profile.sequence?.inputs?.[k.slice("sequence.".length)] || {value: null};
    const details = document.createElement("details");
    const summary = document.createElement("summary");
    summary.textContent = "Input record";
    const content = document.createElement("p");
    const value =
      input.value === null
        ? "Awaiting measurement"
        : JSON.stringify(input.value);
    content.textContent = [k + " = " + value, input.source, input.uncertainty]
      .filter(Boolean)
      .join(" · ");
    details.append(summary, content);
    cells[2].append(details);
  }
}

let selection = 0;
async function load(getData) {
  const token = ++selection;
  try {
    const data = validate(await getData());
    if (token !== selection) return;
    current = data;
    byId("notice").textContent = "";
    render();
  } catch (e) {
    if (token === selection)
      byId("notice").textContent =
        e.message + (current ? " Previous result is still displayed." : "");
  }
}
byId("beam").addEventListener("change", render);
byId("mix").addEventListener("change", render);
byId("file").addEventListener("change", (e) => {
  const f = e.target.files[0];
  if (f) load(async () => JSON.parse(await f.text()));
});
load(async () => {
  const response = await fetch("example-result.json");
  if (!response.ok)
    throw Error("Could not load the example. Open a local result JSON.");
  return response.json();
});
