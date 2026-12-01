from pathlib import Path
import re
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Tokopedia | Product Intelligence",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# PREMIUM NAVY DESIGN SYSTEM
# ============================================================
NAVY = "#102A43"
NAVY_2 = "#173F63"
BLUE = "#3977D5"
TEAL = "#159A8C"
GOLD = "#E5A33D"
MUTED = "#718096"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --navy: #102A43;
    --navy-2: #173F63;
    --blue: #3977D5;
    --ink: #243B53;
    --muted: #718096;
    --line: #E6ECF2;
    --surface: #FFFFFF;
    --canvas: #F4F7FB;
}
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: var(--canvas); color: var(--ink); }
.block-container {
    max-width: 1600px;
    padding: 2rem 2.4rem 3rem;
}
[data-testid="stHeader"] { background: rgba(244,247,251,.88); }
[data-testid="stSidebar"] {
    background: #102A43;
    border-right: 1px solid rgba(255,255,255,.08);
}
[data-testid="stSidebar"] * { color: #EAF1F8 !important; }
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
    color: #C6D5E3 !important; font-weight: 600; font-size: .84rem;
}
[data-testid="stSidebar"] input,
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: #183B5B !important;
    border-color: rgba(255,255,255,.15) !important;
}
[data-testid="stSidebar"] [data-testid="stFileUploader"] section {
    background: #183B5B; border: 1px dashed #64819C; border-radius: 12px;
}
[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.14); }
[data-testid="stSidebar"] button {
    border-radius: 10px; border: 1px solid rgba(255,255,255,.2);
}
.hero {
    background: linear-gradient(115deg, #102A43 0%, #173F63 65%, #24547A 100%);
    padding: 27px 32px; border-radius: 20px; color: white;
    margin: 0 0 24px 0; box-shadow: 0 12px 28px rgba(16,42,67,.14);
    position: relative; overflow: hidden;
}
.hero:after {
    content: ""; position: absolute; width: 260px; height: 260px;
    border: 1px solid rgba(255,255,255,.10); border-radius: 50%;
    right: -55px; top: -125px; box-shadow: 0 0 0 28px rgba(255,255,255,.035),
    0 0 0 58px rgba(255,255,255,.025);
}
.hero-kicker { color: #A9C6E0; font-size: .76rem; font-weight: 800;
    letter-spacing: .14em; text-transform: uppercase; margin-bottom: 8px; }
.hero-title { color: #FFFFFF; font-size: 2rem; line-height: 1.2;
    font-weight: 800; margin: 0 0 8px 0; }
.hero-copy { color: #D5E2EE; font-size: .94rem; margin: 0; }
.section-heading {
    color: #17324D; font-weight: 800; font-size: 1.13rem;
    margin: 8px 0 3px 0;
}
.section-sub { color: #8292A5; font-size: .82rem; margin: 0 0 14px 0; }
.kpi-card {
    background: #FFFFFF; border: 1px solid #E6ECF2; border-radius: 15px;
    padding: 17px 18px 16px; min-height: 112px;
    box-shadow: 0 4px 14px rgba(25,45,70,.035);
}
.kpi-label { color: #718096; font-size: .78rem; font-weight: 700;
    margin-bottom: 10px; }
.kpi-value { color: #17324D; font-size: 1.48rem; line-height: 1.2;
    font-weight: 800; letter-spacing: -.035em; }
.kpi-foot { color: #98A6B5; font-size: .72rem; margin-top: 7px; }
div[data-testid="stTabs"] {
    background: #FFFFFF; border: 1px solid #E6ECF2; border-radius: 14px;
    padding: 7px 10px 0; margin-top: 12px;
}
div[data-testid="stTabs"] button { font-weight: 700; }
div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #173F63; border-bottom-color: #3977D5;
}
div[data-testid="stDataFrame"] {
    border: 1px solid #E6ECF2; border-radius: 12px; overflow: hidden;
}
div[data-testid="stPlotlyChart"] {
    background: #FFFFFF; border: 1px solid #E6ECF2;
    border-radius: 14px; padding: 8px 8px 0;
    box-shadow: 0 4px 14px rgba(25,45,70,.025);
}
div[data-testid="stMetric"] {
    background: white; border: 1px solid #E6ECF2;
    border-radius: 14px; padding: 15px 17px;
}
.stButton > button, .stDownloadButton > button {
    border-radius: 10px; font-weight: 700; min-height: 2.55rem;
}
.stButton > button[kind="primary"] {
    background: #3977D5; border-color: #3977D5;
}
div[data-testid="stAlert"] { border-radius: 12px; }
.footer {
    text-align: center; color: #9AA8B7; font-size: .76rem;
    padding: 22px 0 0; border-top: 1px solid #E6ECF2; margin-top: 28px;
}
@media (max-width: 900px) {
    .block-container { padding: 1.2rem 1rem 2rem; }
    .hero { padding: 22px; }
    .hero-title { font-size: 1.55rem; }
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# DATA UTILITIES
# ============================================================
def to_bool(series):
    return series.astype(str).str.strip().str.lower().map({
        "true": True, "1": True, "yes": True, "ya": True,
        "false": False, "0": False, "no": False, "tidak": False,
    }).fillna(False)


def parse_sold(value):
    if pd.isna(value):
        return 0
    match = re.search(r"(\d[\d.,]*)", str(value).replace(",", "."))
    if not match:
        return 0
    raw = match.group(1)
    try:
        return int(float(raw.replace(".", "")))
    except ValueError:
        return 0


@st.cache_data(show_spinner=False)
def load_data(source):
    data = pd.read_csv(source)
    required = [
        "price_number", "rating", "sold", "category",
        "location", "shop_name", "product_name"
    ]
    missing = [c for c in required if c not in data.columns]
    if missing:
        raise ValueError("Kolom wajib tidak ditemukan: " + ", ".join(missing))

    for col in ["price_number", "rating", "discount_percentage", "shop_tier"]:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce")

    data["free_shipping"] = to_bool(
        data.get("free_shipping", pd.Series(False, index=data.index))
    )
    data["is_ads"] = to_bool(
        data.get("is_ads", pd.Series(False, index=data.index))
    )
    data["sold_estimate"] = data["sold"].apply(parse_sold)

    for source_col, clean_col, fallback in [
        ("category", "category_clean", "Tidak dikategorikan"),
        ("location", "location_clean", "Tidak diketahui"),
        ("shop_name", "shop_clean", "Toko tidak diketahui"),
        ("product_name", "product_clean", "Nama produk tidak tersedia"),
    ]:
        data[clean_col] = data[source_col].fillna(fallback).astype(str).str.strip()
        data.loc[data[clean_col].eq(""), clean_col] = fallback
    return data


def rupiah(value):
    return "—" if pd.isna(value) else f"Rp{value:,.0f}".replace(",", ".")


def chart_layout(fig, height=350):
    fig.update_layout(
        height=height,
        margin=dict(l=12, r=18, t=28, b=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, Arial", color="#526579", size=11),
        legend_title_text="",
        hoverlabel=dict(bgcolor="#102A43", font_color="white"),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#EDF1F6", zeroline=False,
                     linecolor="#E6ECF2", tickfont=dict(color="#718096"))
    fig.update_yaxes(showgrid=False, zeroline=False,
                     tickfont=dict(color="#526579"))
    return fig


def section_title(title, subtitle):
    st.markdown(
        f'<div class="section-heading">{title}</div>'
        f'<div class="section-sub">{subtitle}</div>',
        unsafe_allow_html=True,
    )


def kpi_card(label, value, foot):
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-foot">{foot}</div></div>',
        unsafe_allow_html=True,
    )


# ============================================================
# SIDEBAR: DATA SOURCE AND FILTERS
# ============================================================
with st.sidebar:
    st.markdown("## 🛍️ Product Intelligence")
    st.caption("TOKOPEDIA · ANALYTICS WORKSPACE")
    st.divider()
    st.markdown("### Dataset")
    uploaded = st.file_uploader("Unggah dataset CSV", type=["csv"])

if uploaded is not None:
    source = uploaded
else:
    candidates = [
        p for p in Path(__file__).resolve().parent.glob("*.csv")
        if p.name != "export_filtered.csv"
    ]
    if not candidates:
        st.markdown("""
        <div class="hero">
          <div class="hero-kicker">Product intelligence</div>
          <div class="hero-title">Mulai analisis produk Anda</div>
          <p class="hero-copy">Unggah dataset CSV melalui panel di sebelah kiri untuk menampilkan dashboard.</p>
        </div>
        """, unsafe_allow_html=True)
        st.info("Belum ada dataset CSV yang tersedia.")
        st.stop()
    source = max(candidates, key=lambda p: p.stat().st_mtime)

try:
    df = load_data(source)
except Exception as exc:
    st.error(f"Dataset tidak dapat diproses: {exc}")
    st.stop()

with st.sidebar:
    st.divider()
    st.markdown("### 🔎 Filter analisis")
    categories = sorted(df["category_clean"].unique().tolist())
    locations = sorted(df["location_clean"].unique().tolist())
    chosen_categories = st.multiselect("Kategori", categories, default=categories)
    chosen_locations = st.multiselect("Lokasi toko", locations, default=locations)

    prices = df["price_number"].dropna()
    if not prices.empty:
        pmin, pmax = int(prices.min()), int(prices.max())
        if pmin < pmax:
            selected_price = st.slider(
                "Rentang harga", pmin, pmax, (pmin, pmax),
                format="Rp %d"
            )
        else:
            selected_price = (pmin, pmax)
            st.caption(f"Harga pada dataset: {rupiah(pmin)}")
    else:
        selected_price = (0, 0)

    selected_rating = st.slider("Rating minimum", 0.0, 5.0, 0.0, 0.1)
    only_free = st.checkbox("Hanya produk gratis ongkir", value=False)
    only_ads = st.checkbox("Hanya produk beriklan", value=False)
    if st.button("↺ Reset filter", use_container_width=True):
        st.rerun()
    st.divider()
    st.caption("Gunakan filter untuk mempersempit hasil analisis.")


# ============================================================
# FILTERING
# ============================================================
filtered = df[
    df["category_clean"].isin(chosen_categories)
    & df["location_clean"].isin(chosen_locations)
    & df["price_number"].between(*selected_price)
    & (df["rating"].fillna(0) >= selected_rating)
].copy()

if only_free:
    filtered = filtered[filtered["free_shipping"]]
if only_ads:
    filtered = filtered[filtered["is_ads"]]

# ============================================================
# PAGE HEADER
# ============================================================
st.markdown("""
<div class="hero">
  <div class="hero-kicker">E-commerce analytics · Tokopedia</div>
  <div class="hero-title">Product Intelligence Dashboard</div>
  <p class="hero-copy">Pantau performa produk, harga, penjualan, rating, dan karakteristik toko dalam satu tampilan analitik.</p>
</div>
""", unsafe_allow_html=True)

if filtered.empty:
    st.warning("Tidak ada produk yang sesuai dengan filter. Ubah atau reset filter di panel kiri.")
    st.stop()

total = len(filtered)
avg_price = filtered["price_number"].mean()
avg_rating = filtered["rating"].mean()
sold_total = int(filtered["sold_estimate"].sum())
free_pct = filtered["free_shipping"].mean() * 100
ads_pct = filtered["is_ads"].mean() * 100

st.markdown(
    f'<div style="color:#8292A5;font-size:.82rem;margin:0 0 13px 2px;">'
    f'Menampilkan <b style="color:#173F63">{total:,} dari {len(df):,} produk</b>'
    f' &nbsp;·&nbsp; {filtered["category_clean"].nunique()} kategori'
    f' &nbsp;·&nbsp; {filtered["location_clean"].nunique()} lokasi</div>',
    unsafe_allow_html=True,
)

# Six compact KPI cards
kpis = st.columns(6, gap="small")
kpi_values = [
    ("Total Produk", f"{total:,}", "Produk sesuai filter"),
    ("Rata-rata Harga", rupiah(avg_price), "Harga produk"),
    ("Rata-rata Rating", f"{avg_rating:.2f} / 5" if pd.notna(avg_rating) else "—", "Skala penilaian"),
    ("Estimasi Terjual", f"{sold_total:,}", "Akumulasi estimasi"),
    ("Gratis Ongkir", f"{free_pct:.1f}%", "Proporsi produk"),
    ("Produk Beriklan", f"{ads_pct:.1f}%", "Proporsi produk"),
]
for col, (label, value, foot) in zip(kpis, kpi_values):
    with col:
        kpi_card(label, value, foot)

# ============================================================
# ANALYTICS TABS
# ============================================================
overview_tab, detail_tab = st.tabs(["  📊  Ringkasan Analisis  ", "  📋  Data Produk  "])

with overview_tab:
    section_title("Ikhtisar pasar", "Distribusi harga dan komposisi produk berdasarkan dataset yang telah difilter.")

    left, right = st.columns(2, gap="large")
    with left:
        st.markdown("**Distribusi Harga**")
        price_data = filtered.dropna(subset=["price_number"])
        if not price_data.empty:
            fig = px.histogram(
                price_data, x="price_number", nbins=18,
                labels={"price_number": "Harga (Rp)", "count": "Jumlah produk"},
                color_discrete_sequence=[BLUE],
            )
            fig.update_traces(marker_line_width=0, opacity=.9)
            fig.update_xaxes(tickformat=",.0f")
            st.plotly_chart(chart_layout(fig), use_container_width=True)
        else:
            st.info("Tidak tersedia data harga.")

    with right:
        st.markdown("**Jumlah Produk per Kategori**")
        category_data = (
            filtered.groupby("category_clean").size()
            .reset_index(name="Jumlah").sort_values("Jumlah")
        )
        fig = px.bar(
            category_data, x="Jumlah", y="category_clean", orientation="h",
            labels={"category_clean": "Kategori"},
            color_discrete_sequence=[BLUE], text="Jumlah",
        )
        fig.update_traces(textposition="outside", cliponaxis=False,
                          marker_line=dict(width=0), textfont_size=10)
        st.plotly_chart(
            chart_layout(fig, max(330, 30 * len(category_data))),
            use_container_width=True,
        )

    st.markdown("---")
    section_title("Performa produk & toko", "Temukan produk terlaris, pola rating, dan toko dengan jumlah produk terbanyak.")

    left, right = st.columns(2, gap="large")
    with left:
        st.markdown("**10 Produk dengan Estimasi Penjualan Tertinggi**")
        top = filtered.nlargest(10, "sold_estimate").sort_values("sold_estimate")
        if not top.empty:
            fig = px.bar(
                top, x="sold_estimate", y="product_clean", orientation="h",
                hover_data=["shop_clean", "price_number", "rating"],
                labels={"sold_estimate": "Estimasi terjual", "product_clean": "Produk"},
                color_discrete_sequence=[TEAL],
            )
            fig.update_traces(marker_line=dict(width=0))
            st.plotly_chart(chart_layout(fig, 420), use_container_width=True)
        else:
            st.info("Tidak tersedia data penjualan.")

    with right:
        st.markdown("**Sebaran Rating Produk**")
        rating_data = filtered.dropna(subset=["rating"])
        if not rating_data.empty:
            fig = px.histogram(
                rating_data, x="rating", nbins=10,
                labels={"rating": "Rating", "count": "Jumlah produk"},
                color_discrete_sequence=[GOLD],
            )
            fig.update_xaxes(range=[0, 5])
            fig.update_traces(marker_line_width=0, opacity=.9)
            st.plotly_chart(chart_layout(fig, 420), use_container_width=True)
        else:
            st.info("Tidak tersedia data rating.")

    left, right = st.columns(2, gap="large")
    with left:
        st.markdown("**10 Toko dengan Produk Terbanyak**")
        shops = (
            filtered.groupby("shop_clean").size()
            .reset_index(name="Jumlah").nlargest(10, "Jumlah")
            .sort_values("Jumlah")
        )
        fig = px.bar(
            shops, x="Jumlah", y="shop_clean", orientation="h",
            labels={"shop_clean": "Nama toko"},
            color_discrete_sequence=["#647DA5"], text="Jumlah",
        )
        fig.update_traces(textposition="outside", cliponaxis=False,
                          marker_line=dict(width=0))
        st.plotly_chart(chart_layout(fig, 380), use_container_width=True)

    with right:
        st.markdown("**Komposisi Gratis Ongkir dan Iklan**")
        service = pd.DataFrame({
            "Fitur": ["Gratis ongkir", "Tidak gratis ongkir", "Iklan", "Non-iklan"],
            "Jumlah produk": [
                int(filtered.free_shipping.sum()),
                int((~filtered.free_shipping).sum()),
                int(filtered.is_ads.sum()),
                int((~filtered.is_ads).sum()),
            ],
            "Kelompok": ["Pengiriman", "Pengiriman", "Promosi", "Promosi"],
        })
        fig = px.bar(
            service, x="Fitur", y="Jumlah produk", color="Kelompok",
            barmode="group", text="Jumlah produk",
            color_discrete_sequence=[BLUE, TEAL],
        )
        fig.update_traces(textposition="outside", cliponaxis=False,
                          marker_line=dict(width=0))
        st.plotly_chart(chart_layout(fig, 380), use_container_width=True)

    st.caption(
        "Catatan: estimasi penjualan diambil dari angka pada kolom 'sold'. "
        "Untuk label seperti '40+' atau '500+', angka yang digunakan adalah "
        "batas bawah; hasilnya merupakan estimasi minimum, bukan jumlah penjualan pasti."
    )

with detail_tab:
    section_title("Eksplorasi data produk", "Cari produk atau toko, tinjau atribut, lalu unduh data sesuai filter.")
    search = st.text_input(
        "Cari nama produk atau toko",
        placeholder="Ketik kata kunci produk atau nama toko...",
    )
    table = filtered.copy()
    if search:
        mask = (
            table["product_clean"].str.contains(search, case=False, na=False)
            | table["shop_clean"].str.contains(search, case=False, na=False)
        )
        table = table[mask]

    show_cols = [
        "product_clean", "shop_clean", "category_clean", "location_clean",
        "price_number", "sold", "rating", "discount_percentage",
        "free_shipping", "is_ads",
    ]
    display = table[show_cols].rename(columns={
        "product_clean": "Nama Produk", "shop_clean": "Nama Toko",
        "category_clean": "Kategori", "location_clean": "Lokasi",
        "price_number": "Harga (Rp)", "sold": "Terjual",
        "rating": "Rating", "discount_percentage": "Diskon (%)",
        "free_shipping": "Gratis Ongkir", "is_ads": "Iklan",
    })
    st.caption(f"**{len(display):,}** produk ditemukan")
    st.dataframe(
        display, use_container_width=True, hide_index=True, height=500,
        column_config={
            "Harga (Rp)": st.column_config.NumberColumn(format="Rp %.0f"),
            "Rating": st.column_config.NumberColumn(format="%.1f ⭐"),
            "Diskon (%)": st.column_config.NumberColumn(format="%.1f%%"),
            "Gratis Ongkir": st.column_config.CheckboxColumn(),
            "Iklan": st.column_config.CheckboxColumn(),
        },
    )
    csv = table.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "⬇️ Unduh hasil filter (CSV)", data=csv,
        file_name="tokopedia_produk_terfilter.csv", mime="text/csv",
    )

st.markdown(
    '<div class="footer">TOKOPEDIA PRODUCT INTELLIGENCE &nbsp;·&nbsp; DASHBOARD ANALISIS DATA PRODUK</div>',
    unsafe_allow_html=True,
)
