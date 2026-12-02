"""Frame schedules for tagged and pooled twirls: fair coin, balanced, Thue–Morse.

Shot n of a k-type twirl receives the label

    label(n) = (sum of the base-k digits of n) mod k,

the Prouhet generalisation of the Thue–Morse sequence (k = 2 gives ABBABAAB…).
In every aligned block of k^m shots each label occurs k^(m-1) times and the
labels have equal power sums sum_n n^j for j = 0, …, m-1.  A contrast between
label means therefore cancels shared additive polynomial drift in the shot index up to degree
m-1.  A random cyclic relabelling per block (for k = 2, the block or its
complement) keeps these properties within each block and makes contributions
from distinct block relabellings independent.

The module also gives the closed forms used in the lab note on frame
schedules: the allocation penalty of a fair coin for the tagged difference,
the per-shot variance of the pooled null, the drift leak caused by
branch-dependent cycle times, and the sign pattern of a concatenated echo.

    python frame_schedule.py --types 2 --block 8 --blocks 3 --seed 7
    python frame_schedule.py --types 4 --block 16 --blocks 2 --csv schedule.csv

NumPy only.  SPDX-License-Identifier: MIT
"""
from __future__ import annotations

import argparse
import csv
from operator import index

import numpy as np

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def prouhet_label(n, k=2):
    """(Sum of the base-k digits of n) mod k."""
    n, k = index(n), index(k)
    if n < 0 or k < 2:
        raise ValueError("use a nonnegative shot index and at least two frame types")
    s = 0
    while n:
        s += n % k
        n //= k
    return s % k


def block_order(block, k):
    """m with block = k**m, or ValueError."""
    block, k = index(block), index(k)
    if k < 2:
        raise ValueError("use at least two frame types")
    m, size = 0, 1
    while size < block:
        size *= k
        m += 1
    if size != block or block < k:
        raise ValueError(f"block length {block} is not a power of {k} (at least {k})")
    return m


def schedule(n_blocks, block, k=2, relabel=True, seed=None):
    """Labels for n_blocks aligned blocks of length block = k**m.

    With relabel=True each block's labels are shifted by an independent
    uniform offset mod k.  Returns (labels, offsets) as integer arrays.
    """
    block_order(block, k)
    base = np.array([prouhet_label(n, k) for n in range(block)])
    rng = np.random.default_rng(seed)
    offsets = rng.integers(0, k, n_blocks) if relabel else np.zeros(n_blocks, dtype=int)
    labels = np.concatenate([(base + o) % k for o in offsets]) if n_blocks else np.array([], dtype=int)
    return labels, offsets


def power_sums(labels, k, degree, times=None):
    """Array [j, c] = sum of t**j over shots with label c, for j = 0..degree.

    times defaults to the shot index within the sequence.
    """
    labels = np.asarray(labels)
    t = np.arange(labels.size, dtype=float) if times is None else np.asarray(times, dtype=float)
    return np.array([[float((t[labels == c] ** j).sum()) for c in range(k)] for j in range(degree + 1)])


def cancellation_degree(labels, k, max_degree=12, times=None):
    """Largest d such that all labels share power sums for j = 0..d (-1 if none)."""
    sums = power_sums(labels, k, max_degree, times)
    for j in range(max_degree + 1):
        row = sums[j]
        if not np.allclose(row, row[0], rtol=1e-12, atol=1e-9 * max(1.0, abs(row[0]))):
            return j - 1
    return max_degree


def start_times(labels, cycle_by_label):
    """Shot start times when label c takes cycle_by_label[c] (nominal cycle = 1)."""
    durations = np.asarray(cycle_by_label, dtype=float)[np.asarray(labels)]
    return np.concatenate([[0.0], np.cumsum(durations)[:-1]])


def linear_drift_leak(labels, cycle_by_label):
    """Mean start time of label 0 minus label 1, in nominal cycles.

    For a common additive readout offset drifting by s per cycle, the tagged difference of means is
    biased by s times this leak.
    """
    labels = np.asarray(labels)
    t = start_times(labels, cycle_by_label)
    return float(t[labels == 0].mean() - t[labels == 1].mean())


def arm_estimates(labels, offset, response):
    """Tagged difference D and pooled mean for y_n = offset_n + s_n response_n.

    s_n = +1 for label 0 (branch I) and -1 for label 1 (branch X).  offset is
    a per-shot common additive term, such as a readout offset; response is the
    branch-antisymmetric part, such as the signed Y response to a detuning.
    Both branches must occur. Each term can be a scalar or one value per shot.
    Returns (D, pooled) with D = (mean y | I - mean y | X) / 2.

    Over complete binary Thue–Morse blocks of 2^K shots, a polynomial offset of
    degree <= K-1 cancels in D, which reports the plain mean of the response.
    A polynomial response of degree <= K-1 cancels in the pooled mean, which
    reports the plain mean of the offset.
    """
    labels = np.asarray(labels)
    branch_i = labels == 0
    branch_x = labels == 1
    if labels.ndim != 1 or not (branch_i | branch_x).all():
        raise ValueError("use a one-dimensional schedule of binary I/X labels (0 or 1)")
    if not branch_i.any() or not branch_x.any():
        raise ValueError("both branches need at least one shot")
    b = np.broadcast_to(np.asarray(offset, dtype=float), labels.shape)
    r = np.broadcast_to(np.asarray(response, dtype=float), labels.shape)
    y = b + np.where(branch_i, r, -r)
    return float((y[branch_i].mean() - y[branch_x].mean()) / 2), float(y.mean())


def coin_allocation_penalty(n_shots):
    """Fair coin over two branches: (E[1/n_I + 1/n_X] given both non-empty) / (4/N), and P(empty branch)."""
    n_shots = index(n_shots)
    if n_shots < 2:
        raise ValueError("at least two shots are needed to populate both branches")
    p_empty = 2.0 ** (1 - n_shots)
    # S_n = E[1/K; K>0] for K~Bin(n,1/2), via Pascal's identity.
    inverse = 0.0
    for n in range(1, n_shots + 1):
        inverse = inverse / 2 + (1 - 2.0**(-n)) / n
    mean_inv = 2 * inverse - p_empty / n_shots
    return mean_inv / (1 - p_empty) * n_shots / 4, p_empty


def pooled_null_variance_per_shot(contrast, phi, scheme):
    """N times the variance of the raw pooled mean of +/-1 Y outcomes.

    Branches I and X give mean Y = +V sin(phi) and -V sin(phi).  A balanced
    schedule keeps only projection noise; a fair coin adds the spread of the
    two branch means (law of total variance).
    """
    if scheme == "balanced":
        return 1 - (contrast * np.sin(phi)) ** 2
    if scheme == "coin":
        return 1.0
    raise ValueError("scheme must be 'balanced' or 'coin'")


def concatenated_echo_signs(levels):
    """Toggling-frame signs of a single-axis echo concatenated with itself.

    Level 0 is free evolution (+); each level appends the sign-reversed copy
    of the previous level, as an extra pi pulse would.
    """
    signs = [1]
    for _ in range(levels):
        signs = signs + [-s for s in signs]
    return np.array(signs)


def low_frequency_exponent(labels):
    """Slope of log |sum_n w_n exp(i omega n)|^2 against log omega near zero (k = 2)."""
    w = 1 - 2 * np.asarray(labels, dtype=float)
    omega = np.geomspace(1e-3, 3e-3, 20)
    f = np.abs(np.exp(1j * np.outer(omega, np.arange(w.size))) @ w) ** 2
    return float(np.polyfit(np.log(omega), np.log(f), 1)[0])


def spectral_peak(labels, points=20000):
    """(omega/pi, peak / length) of |sum_n w_n exp(i omega n)|^2 for k = 2."""
    w = 1 - 2 * np.asarray(labels, dtype=float)
    omega = np.linspace(1e-3, np.pi, points)
    f = np.abs(np.exp(1j * np.outer(omega, np.arange(w.size))) @ w) ** 2
    i = int(f.argmax())
    return float(omega[i] / np.pi), float(f[i] / w.size)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--types", type=int, default=2, help="number of twirl elements k")
    p.add_argument("--block", type=int, default=8, help="block length, a power of k")
    p.add_argument("--blocks", type=int, default=4, help="number of blocks")
    p.add_argument("--seed", type=int, default=None, help="seed for per-block relabelling")
    p.add_argument("--no-relabel", action="store_true", help="plain Prouhet–Thue–Morse blocks")
    p.add_argument("--csv", help="write shot,block,offset,label rows to this file")
    a = p.parse_args(argv)
    if a.blocks < 1:
        p.error("--blocks must be positive")
    try:
        m = block_order(a.block, a.types)
    except ValueError as exc:
        p.error(str(exc))
    labels, offsets = schedule(a.blocks, a.block, a.types, not a.no_relabel, a.seed)
    for b in range(a.blocks):
        chunk = labels[b * a.block:(b + 1) * a.block]
        print(f"block {b}  offset {offsets[b]}  " + ("".join(LETTERS[c] for c in chunk) if a.types <= len(LETTERS) else " ".join(map(str, chunk))))
    print(f"each block: every label {a.block // a.types} times; drift cancelled to degree {m - 1}"
          f" (checked: {cancellation_degree(labels[:a.block], a.types)})")
    if a.csv:
        with open(a.csv, "w", newline="") as fh:
            wr = csv.writer(fh)
            wr.writerow(["shot", "block", "offset", "label"])
            for n, c in enumerate(labels):
                wr.writerow([n, n // a.block, offsets[n // a.block], int(c)])
        print("wrote", a.csv)


if __name__ == "__main__":
    main()
