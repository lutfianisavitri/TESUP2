import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import random

# ─────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="RPG Map Adventure",
    page_icon="⚔️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
#  CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=MedievalSharp&family=Crimson+Text:ital,wght@0,400;0,600;1,400&display=swap');

/* Base */
html, body, [data-testid="stAppViewContainer"] {
    background-color: #1a1208;
    color: #e8d5a3;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #110d04 0%, #1e1508 100%);
    border-right: 2px solid #5a3e1b;
}
h1, h2, h3 {
    font-family: 'Crimson Text', serif;
    color: #f0c060;
    letter-spacing: 1px;
}
.stButton > button {
    background: linear-gradient(135deg, #3d2b0f 0%, #5a3e1b 100%);
    color: #f0c060;
    border: 1px solid #7a5a2b;
    border-radius: 4px;
    font-family: 'Crimson Text', serif;
    font-size: 15px;
    padding: 8px 18px;
    transition: all 0.2s;
    width: 100%;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #5a3e1b 0%, #7a5a2b 100%);
    border-color: #f0c060;
    color: #fff8e0;
}
.stTextInput > div > div > input {
    background: #110d04;
    border: 1px solid #5a3e1b;
    color: #e8d5a3;
    border-radius: 4px;
}
/* Log box */
.log-box {
    background: #0e0a02;
    border: 1px solid #3d2b0f;
    border-radius: 6px;
    padding: 14px;
    max-height: 340px;
    overflow-y: auto;
    font-family: 'Crimson Text', serif;
    font-size: 15px;
    line-height: 1.7;
    color: #cdb87a;
}
/* HP bar */
.hp-bar-wrap {
    background: #1e1508;
    border: 1px solid #5a3e1b;
    border-radius: 4px;
    overflow: hidden;
    height: 18px;
    margin-top: 4px;
}
.hp-bar-fill {
    height: 100%;
    background: linear-gradient(90deg, #8b0000, #c0392b, #e74c3c);
    transition: width 0.4s;
}
/* Stat badge */
.stat-badge {
    display: inline-block;
    background: #3d2b0f;
    border: 1px solid #7a5a2b;
    border-radius: 3px;
    padding: 2px 10px;
    margin: 2px 3px;
    font-size: 13px;
    color: #f0c060;
}
/* Location header */
.loc-header {
    font-size: 1.4rem;
    font-family: 'Crimson Text', serif;
    font-weight: 600;
    color: #f0c060;
    border-bottom: 1px solid #5a3e1b;
    padding-bottom: 4px;
    margin-bottom: 8px;
}
/* Divider */
hr { border-color: #3d2b0f; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  GAME LOGIC (pure functions, no class needed for st.session_state)
# ─────────────────────────────────────────────
def build_world():
    G = nx.Graph()
    locs = [
        ("Desa Awal",        "Desa yang damai. Ada penginapan untuk heal.",        ["Potion", "Roti"],           [],                      True),
        ("Hutan Kelam",      "Pohon tinggi nutupin langit. Banyak suara aneh.",    ["Kayu", "Jamur Beracun"],    ["Serigala"],            False),
        ("Gua Kristal",      "Gua indah tapi banyak jebakan.",                     ["Kristal", "Emas", "Kunci Perak"], ["Kelelawar Raksasa"], False),
        ("Kota Besi",        "Kota dengan tembok tinggi. Banyak pedagang.",        ["Pedang", "Armor"],          [],                      True),
        ("Jembatan Tua",     "Jembatan hampir roboh di atas jurang.",              [],                           ["Bandit"],              False),
        ("Menara Penyihir",  "Menara terkunci. Butuh kunci khusus.",               ["Tongkat Sihir"],            [],                      False),
        ("Kawah Naga",       "Sarang naga legendaris. Sangat berbahaya!",          ["Mahkota Naga"],             ["Naga"],                False),
    ]
    for name, desc, items, enemies, safe in locs:
        G.add_node(name, desc=desc, items=list(items), enemies=enemies, is_safe=safe)

    edges = [
        ("Desa Awal",    "Hutan Kelam",     2, 2, False, ""),
        ("Desa Awal",    "Kota Besi",       3, 0, False, ""),
        ("Hutan Kelam",  "Gua Kristal",     2, 3, False, ""),
        ("Hutan Kelam",  "Jembatan Tua",    3, 3, False, ""),
        ("Kota Besi",    "Jembatan Tua",    2, 1, False, ""),
        ("Jembatan Tua", "Menara Penyihir", 2, 2, True,  "Kunci Perak"),
        ("Jembatan Tua", "Kawah Naga",      5, 5, False, ""),
        ("Gua Kristal",  "Kawah Naga",      4, 4, False, ""),
    ]
    for u, v, w, d, locked, key in edges:
        G.add_edge(u, v, weight=w, danger=d, locked=locked, key=key)
    return G


def init_state():
    if "game" not in st.session_state:
        G = build_world()
        st.session_state.game = G
        st.session_state.pos = "Desa Awal"
        st.session_state.hp = 100
        st.session_state.inventory = []
        st.session_state.visited = {"Desa Awal"}
        st.session_state.log = ["⚔️  Selamat datang, Petualang! Kamu bangun di **Desa Awal**.", ""]
        st.session_state.game_over = False


def add_log(msg):
    st.session_state.log.append(msg)


def do_move(dest):
    G = st.session_state.game
    pos = st.session_state.pos

    if dest not in list(G.neighbors(pos)):
        add_log(f"❌ Kamu tidak bisa pergi ke **{dest}** dari sini.")
        return

    edge = G[pos][dest]
    if edge["locked"]:
        if edge["key"] in st.session_state.inventory:
            add_log(f"🔑 Kamu pakai **{edge['key']}** untuk membuka jalan!")
        else:
            add_log(f"🔒 Jalan terkunci! Kamu butuh: **{edge['key']}**")
            return

    add_log(f"🚶 Kamu berjalan menuju **{dest}**...")

    # Random encounter
    if random.randint(1, 10) <= edge["danger"] and not G.nodes[pos]["is_safe"]:
        enemies = ["Goblin", "Serigala", "Bandit", "Slime"]
        enemy = random.choice(enemies)
        dmg = random.randint(5, 20)
        st.session_state.hp -= dmg
        add_log(f"⚠️  Disergap **{enemy}**! Kamu kehilangan **{dmg} HP**!")
        if st.session_state.hp <= 0:
            st.session_state.hp = 0
            st.session_state.game_over = True
            add_log("💀 **KAMU MATI. GAME OVER.**")
            return

    st.session_state.pos = dest
    st.session_state.visited.add(dest)
    node = G.nodes[dest]
    add_log(f"📍 Tiba di **{dest}** — {node['desc']}")
    if node["items"]:
        add_log(f"🎒 Item terlihat: {', '.join(node['items'])}")
    if node["enemies"] and not node["is_safe"]:
        add_log(f"👹 Waspada! Ada: {', '.join(node['enemies'])}")


def do_take(item):
    G = st.session_state.game
    pos = st.session_state.pos
    items = G.nodes[pos]["items"]
    if item in items:
        items.remove(item)
        st.session_state.inventory.append(item)
        add_log(f"✅ Kamu mengambil **{item}**.")
    else:
        add_log(f"❌ **{item}** tidak ada di sini.")


def do_use(item):
    if item not in st.session_state.inventory:
        add_log(f"❌ Kamu tidak punya **{item}**.")
        return
    if item == "Potion":
        heal = 30
        st.session_state.hp = min(100, st.session_state.hp + heal)
        st.session_state.inventory.remove(item)
        add_log(f"🧪 Kamu minum **Potion**. HP +{heal} → {st.session_state.hp}")
    elif item == "Roti":
        heal = 10
        st.session_state.hp = min(100, st.session_state.hp + heal)
        st.session_state.inventory.remove(item)
        add_log(f"🍞 Kamu makan **Roti**. HP +{heal} → {st.session_state.hp}")
    else:
        add_log(f"💡 **{item}** tidak bisa dipakai sekarang.")


def do_shortest_path(target):
    G = st.session_state.game
    pos = st.session_state.pos
    try:
        path = nx.shortest_path(G, pos, target, weight="weight")
        dist = nx.shortest_path_length(G, pos, target, weight="weight")
        add_log(f"🗺️  Jalur ke **{target}**: {' → '.join(path)}")
        add_log(f"📏 Total jarak: **{dist}**")
    except nx.NetworkXNoPath:
        add_log(f"❌ Tidak ada jalur ke **{target}**!")
    except nx.NodeNotFound:
        add_log(f"❌ Lokasi **{target}** tidak ditemukan.")


def draw_map():
    G = st.session_state.game
    pos_layout = nx.spring_layout(G, seed=42, k=1.8)
    pos = st.session_state.pos
    visited = st.session_state.visited

    node_colors = []
    for n in G.nodes():
        if n == pos:
            node_colors.append("#FF5555")
        elif G.nodes[n]["is_safe"]:
            node_colors.append("#55FF99")
        elif n in visited:
            node_colors.append("#55AAFF")
        else:
            node_colors.append("#888888")

    edge_colors = ["#cc3333" if G[u][v]["locked"] else "#8a7a5a" for u, v in G.edges()]
    edge_widths = [G[u][v]["danger"] * 0.6 + 1 for u, v in G.edges()]

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor("#100c02")
    ax.set_facecolor("#100c02")

    nx.draw(G, pos_layout, ax=ax,
            with_labels=True,
            node_color=node_colors,
            node_size=2800,
            font_size=8,
            font_weight="bold",
            font_color="#f0e8c0",
            width=edge_widths,
            edge_color=edge_colors)

    edge_labels = nx.get_edge_attributes(G, "weight")
    nx.draw_networkx_edge_labels(G, pos_layout, edge_labels=edge_labels,
                                  ax=ax, font_color="#c0a860", font_size=8)

    legend_handles = [
        mpatches.Patch(color="#FF5555", label="Lokasi Kamu"),
        mpatches.Patch(color="#55FF99", label="Safe Zone"),
        mpatches.Patch(color="#55AAFF", label="Sudah Dikunjungi"),
        mpatches.Patch(color="#888888", label="Belum Dikunjungi"),
        mpatches.Patch(color="#cc3333", label="Jalan Terkunci"),
    ]
    ax.legend(handles=legend_handles, loc="lower left",
              facecolor="#1e1508", edgecolor="#5a3e1b",
              labelcolor="#e8d5a3", fontsize=8)

    ax.set_title(f"PETA DUNIA  •  Lokasi: {pos}  •  HP: {st.session_state.hp}",
                 color="#f0c060", fontsize=11, pad=10)
    plt.tight_layout()
    return fig


def reset_game():
    for key in ["game", "pos", "hp", "inventory", "visited", "log", "game_over"]:
        if key in st.session_state:
            del st.session_state[key]


# ─────────────────────────────────────────────
#  MAIN UI
# ─────────────────────────────────────────────
init_state()
G = st.session_state.game
pos = st.session_state.pos

# ── SIDEBAR ───────────────────────────────────
with st.sidebar:
    st.markdown("## ⚔️ Status Petualang")
    hp = st.session_state.hp
    hp_pct = max(hp, 0)
    st.markdown(f"**❤️ HP: {hp} / 100**")
    st.markdown(
        f'<div class="hp-bar-wrap"><div class="hp-bar-fill" style="width:{hp_pct}%"></div></div>',
        unsafe_allow_html=True,
    )

    st.markdown("---")
    st.markdown("**📍 Lokasi Saat Ini**")
    st.markdown(f'<span class="stat-badge">{pos}</span>', unsafe_allow_html=True)

    st.markdown("**🗺️ Sudah Dikunjungi**")
    for v in sorted(st.session_state.visited):
        st.markdown(f'<span class="stat-badge">{v}</span>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("**🎒 Inventory**")
    if st.session_state.inventory:
        for item in st.session_state.inventory:
            st.markdown(f'<span class="stat-badge">{item}</span>', unsafe_allow_html=True)
    else:
        st.caption("_(kosong)_")

    st.markdown("---")
    if st.button("🔄 Mulai Ulang"):
        reset_game()
        st.rerun()


# ── MAIN AREA ─────────────────────────────────
st.markdown("# ⚔️ RPG Map Adventure")

col_left, col_right = st.columns([1, 1.2], gap="large")

# ── LEFT: Actions ──────────────────────────────
with col_left:
    node_data = G.nodes[pos]
    st.markdown(f'<div class="loc-header">📍 {pos}</div>', unsafe_allow_html=True)
    st.markdown(f"_{node_data['desc']}_")

    if node_data["is_safe"]:
        st.success("✅ Safe Zone — Aman dari serangan acak.")

    items_here = node_data["items"]
    if items_here:
        st.markdown(f"**Item tersedia:** {', '.join(items_here)}")
    else:
        st.markdown("_Tidak ada item di sini._")

    if node_data["enemies"] and not node_data["is_safe"]:
        st.warning(f"👹 Waspada! Ada: {', '.join(node_data['enemies'])}")

    st.markdown("---")

    # ── MOVE ──────────────────────────────────
    neighbors = list(G.neighbors(pos))
    st.markdown("### 🚶 Pergi ke...")
    cols = st.columns(2)
    for i, nb in enumerate(neighbors):
        edge = G[pos][nb]
        label = f"{'🔒 ' if edge['locked'] else ''}{nb}  (d:{edge['weight']}, ⚠️{edge['danger']})"
        if cols[i % 2].button(label, key=f"move_{nb}"):
            if not st.session_state.game_over:
                do_move(nb)
                st.rerun()

    st.markdown("---")

    # ── ITEMS ──────────────────────────────────
    st.markdown("### 🎒 Item Aksi")
    c1, c2 = st.columns(2)
    with c1:
        if items_here:
            item_take = st.selectbox("Ambil item", items_here, key="sel_take")
            if st.button("✋ Ambil"):
                do_take(item_take)
                st.rerun()
        else:
            st.caption("Tidak ada item untuk diambil.")
    with c2:
        usable = [i for i in st.session_state.inventory if i in ("Potion", "Roti")]
        if usable:
            item_use = st.selectbox("Pakai item", usable, key="sel_use")
            if st.button("🧪 Pakai"):
                do_use(item_use)
                st.rerun()
        else:
            st.caption("Tidak ada item yang bisa dipakai sekarang.")

    st.markdown("---")

    # ── SHORTEST PATH ─────────────────────────
    st.markdown("### 🗺️ Cari Jalur Tercepat")
    all_locs = [n for n in G.nodes() if n != pos]
    target = st.selectbox("Tujuan", all_locs, key="sel_path")
    if st.button("🔍 Cari Jalur"):
        do_shortest_path(target)
        st.rerun()

    # ── GAME OVER ─────────────────────────────
    if st.session_state.game_over:
        st.error("💀 KAMU MATI. GAME OVER. Tekan **Mulai Ulang** di sidebar.")


# ── RIGHT: Map + Log ──────────────────────────
with col_right:
    st.markdown("### 🗺️ Peta Dunia")
    fig = draw_map()
    st.pyplot(fig)
    plt.close(fig)

    st.markdown("---")
    st.markdown("### 📜 Log Perjalanan")
    log_html = "<br>".join(
        f"<span style='color:#aaa'>—</span> {line}" if line else "<br>"
        for line in st.session_state.log[-40:]
    )
    st.markdown(f'<div class="log-box">{log_html}</div>', unsafe_allow_html=True)
