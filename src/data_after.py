import pandas as pd

GC_DATAFRAME = pd.read_csv("data.csv")
UNUSED_DATA = [
    "NOMOR PPK",  # Unusable
    "NO PRANOTA",  # unusable
    "NAMA JASA",  # All "Dermaga"
    "TERMINAL",
]  # Unused Data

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


def clear_data():
    # print("============== Empty ========================")
    cleared_data = GC_DATAFRAME
    for i in UNUSED_DATA:
        cleared_data = cleared_data.drop(i, axis=1)
    cleared_data = cleared_data.dropna()

    # print(cleared_data)

    # Outlier
    # print("============== Outlier ========================")
    jum_prod = cleared_data["JUMLAH PRODUKSI"]
    jum_prod = jum_prod.astype(float)

    dq1 = jum_prod.quantile(0.25)
    dq3 = jum_prod.quantile(0.75)
    iqr = dq3 - dq1
    qmin = dq1 - 1.5 * iqr
    qma = dq3 + 1.5 * iqr

    # Drop Outlier
    outliner = jum_prod[(jum_prod < qmin) | (jum_prod > qma)]
    for i in outliner.index.values.tolist():  # Ignore
        cleared_data = cleared_data.drop(i, axis=0)
    cleared_data = cleared_data.reset_index()
    # print(cleared_data)
    return cleared_data


# Bulanan data extractor, kegunaan untuk mengekstrak data dalam bulanan serta
def mde(column: str, slicer_bulan: str, slicer_tahun: int):
    data = clear_data()

    dataret = data[["TAHUN", "BULAN", column]]
    dataret = dataret[(dataret["BULAN"] == slicer_bulan)]
    dataret = dataret[(dataret["TAHUN"] == slicer_tahun)]
    dataret = dataret.drop(columns="BULAN")
    dataret = dataret.drop(columns="TAHUN")

    dataret = dataret.value_counts().to_frame().reset_index()
    return dataret


# Anually Data Extractor
def ade(column: str, slicer_tahun: int):
    data = clear_data()

    datata = data[["TAHUN", "BULAN", column]]
    datata = datata[(datata["TAHUN"] == slicer_tahun)]
    datata = datata.drop(columns="TAHUN")

    dataret = {"BULAN": [], column: [], "count": []}
    for i in datata[column].unique():
        # print(f"i: {i}")
        for j in datata["BULAN"].unique():
            # print(f"j: {j}")
            # dataret.append(j, [datata[column].unique()[i], datata])
            dataret["BULAN"].append(j)
            dataret[column].append(i)
            dataret["count"].append(
                len(datata[(datata[column] == i) & (datata["BULAN"] == j)])
            )
    # print(pd.DataFrame(dataret))
    return pd.DataFrame(dataret)


def annual_prod(slicer_tahun: int):
    data = clear_data()
    datata = data[["BULAN", "JUMLAH PRODUKSI", "SATUAN", "TAHUN"]]
    datata = datata[(datata["TAHUN"] == slicer_tahun)]
    datata = datata.drop(columns="TAHUN")

    dataret = {"BULAN": [], "JUMLAH PRODUKSI": [], "SATUAN": []}
    for i in datata["BULAN"].unique():
        for j in datata["SATUAN"].unique():
            dataret["BULAN"].append(i)
            dataret["JUMLAH PRODUKSI"].append(
                datata.loc[
                    (datata["BULAN"] == i) & (datata["SATUAN"] == j), "JUMLAH PRODUKSI"
                ].sum()
            )
            dataret["SATUAN"].append(j)

    # print(dataret)
    return pd.DataFrame(dataret)


if __name__ == "__main__":
    adaa = annual_prod(2023)
    # adaa = adaa.sum()
    # adaa = adaa.drop(columns="BULAN")
    print(adaa)
