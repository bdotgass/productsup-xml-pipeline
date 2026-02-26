import pandas as pd
import numpy as np


# ============================================================
# PUBLIC ENTRYPOINT
# ============================================================

def build_xml(df: pd.DataFrame) -> str:
    """
    Build XML for Dry Vertical installation products.
    """
    filtered = _filter_rows(df)
    prepared = _prepare_dataframe(filtered)
    body = "\n".join(prepared.apply(_row_to_xml, axis=1))
    return _xml_header() + body + _xml_footer()


# ============================================================
# FILTERING LOGIC
# ============================================================

def _filter_rows(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df = df[
        df["Installation_Type"].isin(
            ["Horizontal dry installation", "Dry installation"]
        )
    ]

    df = df[df["Product_Type"].isin(["SL1", "SLV", "SEV", "SE1", "SE2"])]

    df = df[(df["List_Price"] != 0) & (df["List_Price"].notnull())]

    return df


# ============================================================
# DATA PREPARATION
# ============================================================

def _prepare_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["First Three"] = df["Product_Description"].str[:-3]
    df["last"] = df["Product_Description"].str[-2:-1]

    df["nondupe"] = np.where(
        df["First Three"].duplicated(keep=False),
        df["First Three"] + "/" + df["last"],
        df["First Three"],
    )

    df.drop_duplicates(subset=["nondupe"], keep="first", inplace=True)

    df["Model_ID"] = np.where(
        df["First Three"].duplicated(keep=False),
        np.where(
            df["Poles"] == 2,
            df["First Three"] + "/" + df["last"],
            df["First Three"] + "/" + df["last"],
        ),
        df["First Three"],
    )

    df.fillna("", inplace=True)
    return df


# ============================================================
# XML ROW BUILDER
# ============================================================

def _row_to_xml(row) -> str:
    prodid = row["Product_Description"].replace(".", "_")
    prodid = "Dimensions_DryVert_" + prodid

    if prodid.endswith("_"):
        prodid = prodid[:-1]

    return f"""<instance name="{prodid}">
<class>
<ref name="ConTab_Dimensions_SL1_SLV"/>
</class>
<chartype value="doublebyte"/>
<attribute name="ModelID" value="{row['Model_ID']}" type="text"/>
<attribute name="Poles" value="{row['Poles']}" type="double"/>
<attribute name="ID" value="{prodid}" type="text"/>
<attribute name="C" value="{row['Dim_C']}" type="double"/>
<attribute name="E" value="{row['Dim_E']}" type="double"/>
<attribute name="F" value="{row['Dim_F']}" type="double"/>
<attribute name="X1" value="{row['Dim_X1']}" type="double"/>
<attribute name="X2" value="{row['Dim_X2']}" type="double"/>
<attribute name="X3" value="{row['Dim_X3']}" type="double"/>
<attribute name="X4" value="{row['Dim_X4']}" type="double"/>
<attribute name="X5" value="{row['Dim_X5']}" type="double"/>
<attribute name="X6" value="{row['Dim_X6']}" type="double"/>
<attribute name="X7" value="{row['Dim_X7']}" type="double"/>
<attribute name="X8" value="{row['Dim_X8']}" type="double"/>
<attribute name="X9" value="{row['Dim_X9']}" type="text"/>
<attribute name="X10" value="{row['Dim_X10']}" type="double"/>
<attribute name="X11" value="{row['Dim_X11']}" type="double"/>
<attribute name="X12" value="{row['Dim_X12']}" type="double"/>
<attribute name="X13" value="{row['Dim_X13']}" type="double"/>
<attribute name="X14" value="{row['Dim_X14']}" type="double"/>
<attribute name="X15" value="{row['DIm_X15']}" type="double"/>
<attribute name="X16" value="{row['Dim_X16']}" type="double"/>
<attribute name="X17" value="{row['Dim_X17']}" type="double"/>
<attribute name="X131" value="{row['Dim_X131']}" type="double"/>
<attribute name="X132" value="{row['Dim_X132']}" type="double"/>
<attribute name="XDt1" value="{row['Dim_XDT1']}" type="double"/>
<attribute name="XDt2" value="{row['Dim_XDT2']}" type="double"/>
<attribute name="DT2" value="{row['Dim_DT2']}" type="double"/>
<attribute name="Dc02" value="{row['Dim_DC02']}" type="double"/>
<attribute name="D02" value="{row['Dim_D02']}" type="double"/>
<attribute name="D2N" value="{row['Dim_D2N']}" type="double"/>
<attribute name="DN2" value="{row['Dim_DN2']}" type="text"/>
<attribute name="XDc3" value="{row['Dim_XDC3']}" type="double"/>
<attribute name="X03" value="{row['Dim_X03']}" type="double"/>
<attribute name="X04" value="{row['Dim_X04']}" type="double"/>
<attribute name="XKN_XM1" value="{row['Dim_XM1']}" type="text"/>
</instance>"""


# ============================================================
# XML WRAPPERS
# ============================================================

def _xml_header() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<FirepondSPCDatabase version="3.0">
<controlnode/>
<models/>
<instances>
<class name="ConTab_Dimensions_SL1_SLV">
"""


def _xml_footer() -> str:
    return """
</class>
</instances>
</FirepondSPCDatabase>"""
