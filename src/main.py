from operator import index
from os import wait, write
from pandas._libs.internals import slice_len
import streamlit as st
import plotly.express as px
from streamlit.commands.page_config import valid_menu_item_key
from streamlit.elements.lib.layout_utils import Gap
from streamlit.runtime.state import session_state

import data_ml
import data_after

import pandas as pd


if "b_tren" not in st.session_state:
    st.session_state.b_tren = True


COLPALL = [
    "#f85552",
    "#f57d26",
    "#dfa000",
    "#3a94c5",
    "#93b259",
    "#df69ba",
    "#939f91",
]

URUTAN_BULAN = [
    "JAN",
    "FEB",
    "MAR",
    "APR",
    "MEI",
    "JUN",
    "JUL",
    "AGT",
    "SEP",
    "OKT",
    "NOV",
    "DES",
]

GC_DATA = pd.DataFrame(
    {
        "first": [0, 2, 4, 1, 4, 5],
        "second": [1, 2, 4, 5, 1, 5],
    }
)

SLTA = {
    "TERATAS 3": 3,
    "TERATAS 5": 5,
    "TERATAS 10": 10,
    "all": 0,
}


st.set_page_config(page_title="Dashboard", layout="wide")


def main():
    # Sidebar
    with st.sidebar:
        # SLICER 1
        with st.container(border=True):
            st.subheader("SLICER WAKTU")
            slicer_tahun = st.selectbox("TAHUN", [2023, 2024])
            if slicer_tahun == 2023:
                slicer_bulan = st.selectbox("BULAN", URUTAN_BULAN)
            else:
                slicer_bulan = st.selectbox("BULAN", URUTAN_BULAN[0:9])
        # SLICER 2
        with st.container(border=True):
            st.subheader("SLICER SPESIFIK")
            slicer_top = st.selectbox("TOP TREN", SLTA)
            slicer_perusahaan = st.selectbox(
                "PERUSAHAAN TERTAGIH", data_ml.NAMA_TERTAGIH
            )

    # DATA TREN BARANG
    datab = data_after.mde("NAMA BARANG", slicer_bulan, slicer_tahun)
    datab_sum = datab["count"].sum()
    if slicer_bulan == "JAN":
        datab_previous_month = None
        drpm = None
    else:
        if slicer_tahun == 2023:
            pmb = URUTAN_BULAN
        else:
            pmb = URUTAN_BULAN[0:9]
        datab_previous_month = data_after.mde(
            "NAMA BARANG", pmb[URUTAN_BULAN.index(slicer_bulan) - 1], slicer_tahun
        )
        datab_previous_month = datab_previous_month["count"].sum()

        if datab_sum > datab_previous_month:
            drpm = f"Bulan Kemarin: {datab_previous_month}"
        else:
            drpm = f"- Bulan Kemarin: {datab_previous_month}"

    datab = datab.sort_values(by="count", ascending=True).nlargest(5, columns="count")

    # DATA TREN PERUSAHAAN TERTAGIH
    datak = data_after.mde("NAMA TERTAGIH", slicer_bulan, slicer_tahun)
    datak = datak.sort_values(by="count", ascending=True).nlargest(5, columns="count")

    # DATA TREN KEMASAN BARANG
    datakem = data_after.mde("KEMASAN BARANG", slicer_bulan, slicer_tahun)
    datakem = datakem.nlargest(3, columns="count")

    datader = data_after.mde("DERMAGA", slicer_bulan, slicer_tahun)
    datajen = data_after.mde("JENIS_BM", slicer_bulan, slicer_tahun)

    datata_barang = data_after.ade("NAMA BARANG", slicer_tahun)
    datata_k = data_after.ade("NAMA TERTAGIH", slicer_tahun)
    datata_kem = data_after.ade("KEMASAN BARANG", slicer_tahun)

    datata_prod = data_after.annual_prod(slicer_tahun)

    figura1 = px.pie(
        datader,
        values="count",
        names="DERMAGA",
        title=f"TOP DERMAGA BULAN {slicer_bulan} {slicer_tahun}",
        color=COLPALL[0 : len(datader["DERMAGA"].unique())],
    )
    figura2 = px.pie(
        datajen,
        values="count",
        names="JENIS_BM",
        title=f"TOP BM BULAN {slicer_bulan} {slicer_tahun}",
        color=COLPALL[0 : len(datajen["JENIS_BM"].unique())],
    )

    # LOOKS TREN

    prod_clust = data_ml.production_clust_data()

    lifetime_perusahaan = data_ml.rust_lifetime(slicer_perusahaan, slicer_tahun)
    (data_polpod, total_polpod) = data_ml.polpod(slicer_perusahaan, slicer_tahun)

    with st.container(border=True):
        colsh1, colsh2 = st.columns([5, 2], gap="large")
        with colsh1:
            st.title("DASHBOARD PERUSAHAAN")
        with colsh2:
            st.metric("Total", value=datab_sum, delta=drpm)

    # Column 1
    with st.container(border=True):
        colsr1 = st.columns(2)
        show_ls = [
            [datab, "NAMA BARANG"],
            [datak, "NAMA TERTAGIH"],
        ]
        for i, j in zip(show_ls, colsr1):
            with j:
                with st.container(border=True):
                    st.subheader(f"TOP {len(i[0])} {i[1]} DI BULAN {slicer_bulan}")
                    st.bar_chart(
                        i[0],
                        y="count",
                        x=i[1],
                        sort=False,
                        color=COLPALL[4],
                        x_label="",
                        y_label="",
                    )

    # Column 2
    with st.container(border=True):
        colsr2 = st.columns(3)
        show_ys = [
            [datata_barang, "NAMA BARANG"],
            [datata_k, "NAMA TERTAGIH"],
        ]
        for i, j in zip(show_ys, colsr2[0:2]):
            with j:
                with st.container(border=True):
                    st.subheader(f"FREQUENSI {i[1]} DALAM SATU TAHUN")
                    i[0]["BULAN"] = pd.Categorical(
                        i[0]["BULAN"], categories=URUTAN_BULAN, ordered=True
                    )

                    if SLTA[slicer_top] > 0:
                        topmarkitop = i[0].drop(columns="BULAN")
                        topmarkitop = topmarkitop.groupby(i[1], as_index=False).sum()
                        topmarkitop = topmarkitop.nlargest(
                            SLTA[slicer_top], columns="count"
                        )
                    else:
                        topmarkitop = None

                    i[0] = i[0].sort_values("BULAN")

                    i[0] = i[0].pivot(index="BULAN", columns=i[1], values="count")

                    if topmarkitop is not None:
                        i[0] = i[0][topmarkitop[i[1]]]
                    else:
                        pass

                    st.line_chart(
                        i[0],
                        x_label="",
                        y_label="",
                    )

        with colsr2[2]:
            with st.container(border=True):
                st.subheader("FREQUENSI JUMLAH PRODUKSI DALAM SATU TAHUN")
                datata_prod["BULAN"] = pd.Categorical(
                    datata_prod["BULAN"], categories=URUTAN_BULAN, ordered=True
                )
                datata_prod = datata_prod.sort_values("BULAN")

                datata_prod = datata_prod.pivot(
                    index="BULAN", columns="SATUAN", values="JUMLAH PRODUKSI"
                )
                st.line_chart(
                    datata_prod,
                    x_label="",
                    y_label="",
                )

    with st.container(border=True):
        colsr3 = st.columns([4, 2], gap="medium")
        with colsr3[0]:
            with st.container(border=True):
                st.subheader(f"TOP KEMASAN BARANG DI BULAN {slicer_bulan}")
                st.bar_chart(
                    datakem,
                    y="count",
                    x="KEMASAN BARANG",
                    sort=False,
                    color=COLPALL[4],
                    x_label="",
                    y_label="",
                )
            with st.container(border=True):
                st.subheader(f"FREQUENSI KEMASAN BARANG PADA TAHUN {slicer_tahun}")
                datata_kem["BULAN"] = pd.Categorical(
                    datata_kem["BULAN"], categories=URUTAN_BULAN, ordered=True
                )

                if SLTA[slicer_top] > 0:
                    topmarkitop = datata_kem.drop(columns="BULAN")
                    topmarkitop = topmarkitop.groupby(
                        "KEMASAN BARANG", as_index=False
                    ).sum()
                    topmarkitop = topmarkitop.nlargest(
                        SLTA[slicer_top], columns="count"
                    )
                else:
                    topmarkitop = None

                datata_kem = datata_kem.sort_values("BULAN")

                datata_kem = datata_kem.pivot(
                    index="BULAN", columns="KEMASAN BARANG", values="count"
                )

                if topmarkitop is not None:
                    datata_kem = datata_kem[topmarkitop["KEMASAN BARANG"]]
                else:
                    pass

                st.line_chart(
                    datata_kem,
                    x_label="",
                    y_label="",
                )
        with colsr3[1]:
            with st.container(border=True):
                st.plotly_chart(figura1)
            with st.container(border=True):
                st.plotly_chart(figura2)

    with st.container(border=True):
        st.title(f"PROFIL PERUSAHAAN {slicer_perusahaan}")
    with st.container(border=True):
        # LIFETIME PERUSAHAAN
        with st.container(border=True):
            st.subheader(f"JUMLAH PRODUKSI {slicer_perusahaan} DI TAHUN {slicer_tahun}")
            lifetime_perusahaan["BULAN"] = pd.Categorical(
                lifetime_perusahaan["BULAN"],
                categories=URUTAN_BULAN,
                ordered=True,
            )
            lifetime_perusahaan.sort_values("BULAN")

            lifetime_perusahaan = lifetime_perusahaan.pivot(
                index="BULAN", columns="SATUAN", values="JUMLAH PRODUKSI"
            )
            st.line_chart(lifetime_perusahaan, x_label="", y_label="")
        # // DESCRIPTION MORE
        with st.container(border=True):
            st.header(f"INFORMASI TERKAIT {slicer_perusahaan}")
            st.subheader(
                f"DIANTARA PERUSAHAAN LAINNYA, {slicer_perusahaan} DAPAT DIGOLONGKAN :green-background[{data_ml.deskripsi_cluster(slicer_perusahaan, slicer_tahun)}]"
            )
            st.markdown(
                f"""DAN DIANTARA {total_polpod} AKTIVITAS, 
                    PERUSAHAAN {slicer_perusahaan} DOMINAN DALAM MENGGUNAKAN POL - POD BERUPA: :green-background[{data_polpod["POLPOD"][0]}] dengan total: :green-background[{data_polpod["COUNT"][0]} KALI]"""
            )

    with st.container(border=True):
        with st.expander("DataFrame"):
            st.dataframe(prod_clust)


# st.


if __name__ == "__main__":
    main()
