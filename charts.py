"""Charts for the Kirana10 Round 1 board report."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

plt.rcParams.update({
    "font.family": ["Noto Sans Display", "DejaVu Sans"],
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.8,
    "axes.axisbelow": True, "figure.dpi": 160, "savefig.bbox": "tight",
    "axes.titlesize": 13, "axes.titleweight": "bold", "axes.labelsize": 10,
    "xtick.labelsize": 9, "ytick.labelsize": 9, "legend.frameon": False,
})
INK = "#1b1b1b"; RED = "#c0392b"; GREEN = "#1e8449"; BLUE = "#1f4e79"; GREY = "#8c8c8c"; AMBER = "#d68910"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs")
os.makedirs(OUT, exist_ok=True)
M = ["Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"]


def save(fig, name):
    p = os.path.join(OUT, name)
    fig.savefig(p)
    plt.close(fig)
    print("wrote", p)


def fig_monthly():
    t = pd.read_csv("tables/monthly.csv")
    dash = t.dash_gmv.values / 1e7
    clean = t.clean_gmv.values / 1e7
    net = t.clean_net.values / 1e7
    cm = t.clean_cm.values / 1e5
    x = np.arange(len(M))
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 3.9), gridspec_kw={"width_ratios": [1.25, 1]})
    a = ax[0]
    a.bar(x - 0.27, dash, 0.26, color="#c9d6e3", label="Dashboard GMV")
    a.bar(x, clean, 0.26, color=BLUE, label="Clean GMV")
    a.bar(x + 0.27, net, 0.26, color="#7fa8c9", label="Clean net revenue")
    a.set_xticks(x); a.set_xticklabels(M)
    a.set_ylabel("₹ crore")
    a.set_title("GMV grew 82%, net revenue 41%")
    a.legend(loc="upper left", fontsize=8)
    for i in (0, 7):
        a.annotate(f"{clean[i]:.2f}", (i, clean[i]), ha="center", va="bottom", fontsize=8, color=BLUE)
        a.annotate(f"{net[i]:.2f}", (i + 0.27, net[i]), ha="center", va="bottom", fontsize=8, color="#3d6f96")
    b = ax[1]
    cols = [GREEN if v >= 0 else RED for v in cm]
    b.bar(x, cm, 0.6, color=cols)
    b.axhline(0, color=INK, lw=0.8)
    b.set_xticks(x); b.set_xticklabels(M)
    b.set_ylabel("₹ lakh")
    b.set_title("Contribution margin flipped sign in October")
    for i in (0, 7):
        b.annotate(f"{cm[i]:+.0f}", (i, cm[i]), ha="center", va="bottom" if cm[i] > 0 else "top", fontsize=8)
    save(fig, "monthly.png")


def fig_bridge():
    br = pd.read_csv("tables/bridge.csv")
    start, end = 18.13, -69.92
    labels = ["Sep CM/order"] + [c.replace(" (", "\n(") for c in br.cause] + ["Nov CM/order"]
    vals = [start] + list(br.delta) + [end]
    fig, ax = plt.subplots(figsize=(11.5, 4.3))
    run = 0
    for i, (lab, v) in enumerate(zip(labels, vals)):
        if i == 0:
            ax.bar(i, v, color=BLUE); run = v
            ax.annotate(f"{v:+.2f}", (i, v), ha="center", va="bottom", fontsize=10, fontweight="bold")
        elif i == len(labels) - 1:
            ax.bar(i, v, color=RED)
            ax.annotate(f"{v:+.2f}", (i, v), ha="center", va="bottom", fontsize=10, fontweight="bold")
        else:
            col = GREEN if v > 0 else RED
            ax.bar(i, v, bottom=run, color=col)
            ax.plot([i - 0.4, i + 0.4], [run, run], color=GREY, lw=0.8, ls=":")
            if abs(v) < 4:
                ax.annotate(f"{v:+.2f}", (i, run + 6 if v > 0 else run + 3), ha="center",
                            va="bottom", fontsize=9, color=col, fontweight="bold")
                ax.plot([i, i], [run + v, run + 3 if v > 0 else run + 1.5], color=col, lw=0.7)
            else:
                ax.annotate(f"{v:+.2f}", (i, run + v / 2), ha="center", va="center", fontsize=9,
                            color="white", fontweight="bold")
            run += v
    ax.axhline(0, color=INK, lw=0.9)
    ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_ylabel("₹ per delivered order")
    ax.set_ylim(-80, 36)
    ax.set_title("Margin bridge: ₹18.13 in September to ₹-69.92 in November (₹ per delivered order)", pad=14)
    save(fig, "bridge.png")


def fig_discount():
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 3.6))
    t = pd.read_csv("tables/monthly.csv")
    disc = (t.clean_gmv - t.clean_net + 0)  # not used
    d = pd.read_csv("tables/coupons.csv")
    # discount by month from monthly: recompute from gmv-net+fee is messy; use stored values
    months = M
    disc_lakh = [5.5, 6.3, 6.8, 7.7, 8.7, 9.2, 81.7, 86.3]
    rate = [2.8, 3.2, 3.5, 3.6, 3.7, 3.6, 25.2, 24.5]
    a = ax[0]
    a.bar(months, disc_lakh, color=[GREY] * 6 + [RED] * 2)
    a.set_ylabel("₹ lakh of discount given")
    a.set_title("Discounts: ₹9 lakh in September, ₹82-86 lakh after FEST50")
    for i, v in enumerate(disc_lakh):
        a.annotate(f"{v:.0f}", (i, v), ha="center", va="bottom", fontsize=8)
    b = ax[1]
    b.plot(months, rate, marker="o", color=RED, lw=2)
    b.set_ylabel("% of GMV given away")
    b.set_title("Discount rate: 3.6% to 25%")
    b.set_ylim(0, 30)
    for i, v in enumerate(rate):
        b.annotate(f"{v:.1f}", (i, v), ha="center", va="bottom", fontsize=8)
    save(fig, "discount.png")


def fig_version():
    cities = ["Pune", "Lucknow", "Jaipur", "Hyderabad", "Delhi", "Mumbai", "Bengaluru"]
    c49 = [6.078, 4.337, 4.808, 9.611, 10.083, 10.598, 11.165]
    c50 = [6.852, 5.010, 5.560, 10.357, 10.800, 11.336, 11.874]
    share = [85, 85, 85, 12, 12, 12, 12]
    fig, ax = plt.subplots(figsize=(11.5, 3.8))
    y = np.arange(len(cities))
    for i in range(len(cities)):
        ax.plot([c49[i], c50[i]], [i, i], color="#c9c9c9", lw=3, zorder=1)
    ax.scatter(c49, y, color=GREY, s=60, label="v4.9", zorder=2)
    ax.scatter(c50, y, color=BLUE, s=60, label="v5.0", zorder=3)
    for i in range(len(cities)):
        ax.annotate(f"+{c50[i]-c49[i]:.2f}pp", (max(c49[i], c50[i]) + 0.18, i), va="center", fontsize=8, color=GREEN)
        ax.annotate(f"{share[i]}% on 5.0", (0.6, i), va="center", fontsize=7.5, color=GREY)
    ax.set_yticks(y); ax.set_yticklabels(cities)
    ax.set_xlabel("Conversion, orders placed ÷ sessions, Sep-Nov (%)")
    ax.set_xlim(0.3, 13.2)
    ax.set_title("v5.0 beats v4.9 in every city; the blended number is dragged down by where it shipped first")
    ax.legend(loc="lower right", fontsize=8)
    save(fig, "version.png")


def fig_refunds():
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 3.6))
    months = ["Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"]
    per_order = [3.13, 3.06, 3.23, 3.33, 6.85, 11.95, 11.72, 10.29]
    ring = [0, 0, 0, 0, 1.90, 5.08, 7.15, 6.52]
    other = [1.40, 1.39, 1.50, 1.68, 1.91, 1.89, 2.57, 2.62]
    a = ax[0]
    a.bar(months, other, color=GREY, label="All other accounts")
    a.bar(months, ring, bottom=other, color=RED, label="126 ring accounts")
    a.set_ylabel("₹ lakh refunded")
    a.set_title("Refunds: ₹1.4 lakh a month to ₹9 lakh, ring accounts in red")
    a.legend(fontsize=8)
    b = ax[1]
    b.plot(months, per_order, marker="o", color=RED, lw=2)
    b.set_ylabel("₹ refunded per delivered order")
    b.set_title("Refunds per order tripled")
    for i, v in enumerate(per_order):
        b.annotate(f"{v:.1f}", (i, v), ha="center", va="bottom", fontsize=8)
    save(fig, "refunds.png")


def fig_store():
    st = pd.read_csv("tables/stores.csv")
    b3 = st[st.store_id == "B03"].sort_values("month")
    peer = st[st.store_id != "B03"].groupby("month").apply(
        lambda s: (s.mins * s.orders).sum() / s.orders.sum(), include_groups=False).sort_index()
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 3.6))
    a = ax[0]
    a.plot(M, b3.mins.values, marker="o", color=RED, lw=2, label="B03 minutes")
    a.plot(M, peer.values, marker="o", color=GREY, lw=1.5, label="other stores")
    a.set_ylabel("mean delivery minutes")
    a.set_title("B03: delivery time +7 minutes from September")
    a.legend(fontsize=8)
    b = ax[1]
    late = (b3.late * 100).values
    b.bar(M, late, color=[GREY] * 5 + [RED] * 3)
    b.axhline(25, color=INK, ls="--", lw=0.9)
    b.annotate("25% threshold", (-0.4, 26), ha="left", va="bottom", fontsize=7.5, color="#444")
    b.set_ylabel("% of orders late")
    b.set_title("B03 late share: 3% to 69%")
    for i, v in enumerate(late):
        b.annotate(f"{v:.0f}%", (i, v), ha="center", va="bottom", fontsize=8)
    save(fig, "store.png")


def fig_channel():
    ch = pd.read_csv("tables/channels.csv")
    ch = ch[ch.channel != "organic"].sort_values("cac")
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 3.5))
    a = ax[0]
    a.bar(ch.channel, ch.cac, color=[GREEN, BLUE, BLUE, RED])
    a.set_ylabel("₹ per signup (CAC)")
    a.set_title("October CAC by channel")
    for i, v in enumerate(ch.cac):
        a.annotate(f"₹{v:,.0f}", (i, v), ha="center", va="bottom", fontsize=9)
    b = ax[1]
    b.bar(ch.channel, ch.signups, color=[GREEN, BLUE, BLUE, RED])
    b.set_ylabel("signups in October")
    b.set_title("Signups bought for that spend")
    for i, v in enumerate(ch.signups):
        b.annotate(f"{v:,}", (i, v), ha="center", va="bottom", fontsize=9)
    save(fig, "channel.png")


def fig_retention():
    fig, ax = plt.subplots(figsize=(6.2, 3.2))
    vals = [72.87, 59.18]
    ax.bar(["On-time first order", "Late first order"], vals, color=[GREEN, RED], width=0.5)
    ax.set_ylabel("% who order again within 30 days")
    ax.set_ylim(0, 85)
    for i, v in enumerate(vals):
        ax.annotate(f"{v:.1f}%", (i, v), ha="center", va="bottom", fontsize=11, fontweight="bold")
    ax.set_title("A late first delivery costs 13.7 points of repeat")
    save(fig, "retention.png")


if __name__ == "__main__":
    fig_monthly(); fig_bridge(); fig_discount(); fig_version(); fig_refunds(); fig_store(); fig_channel(); fig_retention()
