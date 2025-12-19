import pandas as pd

from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.cluster import AgglomerativeClustering

import data_after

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

NAMA_TERTAGIH = list(data_after.clear_data()["NAMA TERTAGIH"].unique())

DESKRIPSI_CLUSTER = {
    0: """BERDASARKAN JUMLAH PRODUKSINYA, PERUSAHAAN INI ADA DI TINGKATAN MENENGAH DENGAN KECENDRUNGAN BARANG - BARANG""",
    1: "",
    2: "",
    3: "",
}


# fungsi untuk return dataset bersih yang telah dilakukan clustering
def production_clust_data():
    df = data_after.clear_data()
    data_clust = df[["NAMA TERTAGIH", "NAMA BARANG", "JUMLAH PRODUKSI", "JENIS_BM"]]

    categorical_data_clust = data_clust.select_dtypes(include=["object"]).columns

    label_encoders1 = {}

    for col in categorical_data_clust:
        le = LabelEncoder()
        data_clust[col] = le.fit_transform(data_clust[col].astype(str))
        label_encoders1[col] = le

    X = data_clust
    scaler = StandardScaler()
    x_scale = scaler.fit_transform(X)

    x_scale = pd.DataFrame(x_scale, columns=(["col1", "col2", "col3", "col4"]))

    ACDC = AgglomerativeClustering(n_clusters=5)
    yhat_AC = ACDC.fit_predict(x_scale)

    x_scale["Clusters"] = yhat_AC
    df["Clusters"] = yhat_AC
    return df


# Fungsi untuk return data dalam format keaktivan suatu perusahaan dalam satu tahun
def rust_lifetime(slicer_perusahaan, slicer_tahun: int):
    data = data_after.clear_data()

    data = data[["TAHUN", "BULAN", "NAMA TERTAGIH", "JUMLAH PRODUKSI", "SATUAN"]]
    data = data[(data["NAMA TERTAGIH"] == slicer_perusahaan)]
    data = data[(data["TAHUN"] == slicer_tahun)]

    data = data.drop(columns=["TAHUN", "NAMA TERTAGIH"])

    dataret = {"BULAN": [], "JUMLAH PRODUKSI": [], "SATUAN": []}
    if slicer_tahun == 2023:
        our_bulan = URUTAN_BULAN
    else:
        our_bulan = URUTAN_BULAN[0:9]
    for i in our_bulan:
        for j in data["SATUAN"].unique():
            dataret["BULAN"].append(i)
            dataret["JUMLAH PRODUKSI"].append(
                data.loc[
                    (data["BULAN"] == i) & (data["SATUAN"] == j), "JUMLAH PRODUKSI"
                ].sum()
                or 0
            )
            dataret["SATUAN"].append(j)

    return pd.DataFrame(dataret)


# FUngsi untuk menghitung Jumlah POL -> POD dari suatu perusahaan
def polpod(slicer_perusahaan, slicer_tahun: int):
    data = data_after.clear_data()
    data = data[["TAHUN", "NAMA TERTAGIH", "POL", "POD", "COUNT"]]

    data = data[(data["NAMA TERTAGIH"] == slicer_perusahaan)]
    data = data[(data["TAHUN"] == slicer_tahun)]
    data = data.drop(columns=["TAHUN", "NAMA TERTAGIH"])

    # // Return POL->POD yang paling tinggi itu sendiri (2 saja mungkin)
    data["POLPOD"] = data["POL"] + " - " + data["POD"]
    data = data.drop(columns=["POL", "POD"])
    data = data.groupby("POLPOD", as_index=False).sum()
    dataret = data.nlargest(2, columns="COUNT")
    total = data["COUNT"].sum()
    return (dataret, total)


if __name__ == "__main__":
    # data = data_after.clear_data()
    # data = data[["POL", "POD"]]
    # data1 = data[(data["POL"] == "MOROWALI") & (data["POD"] == "TANJUNG PERAK")]
    # data2 = data[(data["POL"] == "TANJUNG PERAK") & (data["POD"] == "TANJUNG PERAK")]
    # print(len(data1))
    # print(len(data2))
    (dat, tot) = polpod("PT MITRA SEJATI TRANSPORT", 2023)
    print(dat)
    print(tot)
