import pandas as pd
import numpy as np


def build_xml(df: pd.DataFrame) -> str:
    """
    Build XML for Autocoupling products 
    """
    autocouplingdf = df[
        (df["Installation_Type"].isin(
            ["Submerged w. cooling jacket", "Submerged w/o cooling jacket"]
        ))
        & (df["Product_Type"].isin(["SL1", "SLV", "SEV", "SE1", "SE2"]))
    ].copy()

    autocouplingdf["First Three"] = autocouplingdf["Product_Description"].str[:-3]
    autocouplingdf["last"] = autocouplingdf["Product_Description"].str[-2:-1]
    autocouplingdf["nondupe"] = np.where(
        autocouplingdf["First Three"].duplicated(keep=False),
        autocouplingdf["First Three"] + "/" + autocouplingdf["last"],
        autocouplingdf["First Three"],
    )

    autocouplingdf = autocouplingdf[
        (autocouplingdf["List_Price"] != 0)
        & (autocouplingdf["List_Price"].notnull())
    ].copy()

    autocouplingdf.drop_duplicates(subset=["nondupe"], keep="first", inplace=True)

    autocouplingdf["Model_ID"] = np.where(
        autocouplingdf["First Three"].duplicated(keep=False),
        np.where(
            autocouplingdf["Poles"] == 2,
            autocouplingdf["First Three"] + "/" + autocouplingdf["last"],
            autocouplingdf["First Three"] + "/" + autocouplingdf["last"],
        ),
        autocouplingdf["First Three"],
    )

    autocouplingdf.fillna("", inplace=True)

    body = "\n".join(autocouplingdf.apply(_autocoupling_row_to_xml, axis=1))

    stringbegin = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<FirepondSPCDatabase version="3.0">
<controlnode/>
<models/>
<instances>
<class name="ConTab_Dimensions_SL1_SLV">
"""
    stringend = """
</class>
</instances>
</FirepondSPCDatabase>"""

    return stringbegin + body + stringend


def _autocoupling_row_to_xml(row) -> str:
    prodid = row["Product_Description"].replace(".", "_")
    prodid = "Dimensions_AutoCoupling_" + prodid
    if prodid.endswith("_"):
        prodid = prodid[:-1]

    modid = row["Product_Description"]
    if modid.endswith("."):
        modid = modid[:-1]

    return f"""<instance name="{prodid}">
<class>
<ref name="ConTab_Dimensions_SL1_SLV"/>
</class>
<chartype value="doublebyte"/>
<attribute name="ModelID" value="{row["Model_ID"]}" type="text"/>
<attribute name="Poles" value="{row["Poles"]}" type="double"/>
<attribute name="ID" value="{prodid}" type="text"/>
<attribute name="C" value="{row["Dim_C"]}" type="double"/>
<attribute name="F" value="{row["Dim_F"]}" type="double"/>
<attribute name="Z01" value="{row["Dim_Z01"]}" type="text"/>
<attribute name="Z1" value="{row["Dim_Z1"]}" type="double"/>
<attribute name="Z2" value="{row["Dim_Z2"]}" type="double"/>
<attribute name="Z3" value="{row["Dim_Z3"]}" type="double"/>
<attribute name="Z4" value="{row["Dim_Z4"]}" type="double"/>
<attribute name="Z6" value="{row["Dim_Z6"]}" type="double"/>
<attribute name="Z7" value="{row["Dim_Z7"]}" type="double"/>
<attribute name="Z8" value="{row["Dim_Z8"]}" type="double"/>
<attribute name="Z9" value="{row["Dim_Z9"]}" type="double"/>
<attribute name="Z10" value="{row["Dim_Z10"]}" type="double"/>
<attribute name="Z11" value="{row["Dim_Z11"]}" type="double"/>
<attribute name="Z12a" value="{row["Dim_Z12a"]}" type="double"/>
<attribute name="Z12b" value="{row["Dim_Z12b"]}" type="double"/>
<attribute name="Z13" value="{row["Dim_Z13"]}" type="double"/>
<attribute name="Z14" value="{row["Dim_Z14"]}" type="double"/>
<attribute name="Z15" value="{row["Dim_Z15"]}" type="double"/>
<attribute name="Z16" value="{row["Dim_Z16"]}" type="double"/>
<attribute name="Z17" value="{row["Dim_Z17g"]}" type="double"/>
<attribute name="Z23_STD" value="{row["Dim_Z23"]}" type="double"/>
<attribute name="Z23_EX" value="{row["Dim_Z23"]}" type="double"/>
<attribute name="S3OPR_STD" value="{row["Dim_S3OPR"]}" type="double"/>
<attribute name="S3OPR_EX" value="{row["Dim_S3OPR"]}" type="double"/>
<attribute name="ZDC1" value="{row["Dim_ZDC1"]}" type="double"/>
<attribute name="ZDN1" value="{row["Dim_ZDN1"]}" type="text"/>
<attribute name="ZDT1" value="{row["Dim_ZDT1"]}" type="double"/>
<attribute name="ZL1" value="{row["Dim_ZL1"]}" type="double"/>
<attribute name="ZL2" value="{row["Dim_ZL2"]}" type="double"/>
<attribute name="ZM" value="{row["Dim_ZM"]}" type="text"/>
</instance>"""
