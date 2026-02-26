import pandas as pd
import numpy as np


# ============================================================
# PUBLIC ENTRYPOINT
# ============================================================

def build_xml(df: pd.DataFrame) -> str:
    """
    Build XML for Ring Stand installation products.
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
            ["Submerged w. cooling jacket", "Submerged w/o cooling jacket"]
        )
    ]

    df = df[df["Product_Type"].isin(["SL1", "SLV", "SEV", "SE1"])]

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
    prodid = "Dimensions_RingStand_" + prodid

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
<attribute name="Y02" value="{row['Dim_Y02']}" type="double"/>
<attribute name="Y1" value="{row['Dim_Y1']}" type="double"/>
<attribute name="Y2" value="{row['Dim_Y2']}" type="double"/>
<attribute name="Y3" value="{row['Dim_Y3']}" type="double"/>
<attribute name="Y4" value="{row['Dim_Y4']}" type="double"/>
<attribute name="Y5" value="{row['Dim_Y5']}" type="double"/>
<attribute name="HCL" value="{row['Dim_HCL']}" type="double"/>
<attribute name="HCH" value="{row['Dim_HCH']}" type="double"/>
<attribute name="DSTH" value="{row['Dim_DSTH']}" type="double"/>
<attribute name="D" value="{row['Dim_D']}" type="double"/>
<attribute name="F" value="{row['Dim_F']}" type="double"/>
<attribute name="V1" value="{row['Dim_V1']}" type="double"/>
<attribute name="V2" value="{row['Dim_V2']}" type="double"/>
<attribute name="V3" value="{row['Dim_V3']}" type="double"/>
<attribute name="V4" value="{row['Dim_V4']}" type="double"/>
<attribute name="V5" value="{row['Dim_V5']}" type="double"/>
<attribute name="V6" value="{row['Dim_V6']}" type="double"/>
<attribute name="V7" value="{row['Dim_V7']}" type="double"/>
<attribute name="V0" value="{row['Dim_D02']}" type="double"/>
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
