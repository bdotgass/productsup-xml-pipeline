import pandas as pd
import numpy as np


# ============================================================
# PUBLIC ENTRYPOINTS
# ============================================================

def build_xml_stdpumps(df: pd.DataFrame, pn_list_df: pd.DataFrame) -> str:
    """
    Build XML for CRN Standard Pumps.
    """
    filtered = _filter_stdpumps(df, pn_list_df)
    prepared = _prepare_stdpumps(filtered)
    body = "\n".join(prepared.apply(_row_to_xml_stdpumps, axis=1))
    return _xml_header_stdpumps() + body + _xml_footer()


def build_xml_dimdata(df: pd.DataFrame, pn_list_df: pd.DataFrame) -> str:
    """
    Build XML for CRN Dimensional Data.
    """
    filtered = _filter_dimdata(df, pn_list_df)
    prepared = _prepare_dimdata(filtered)
    body = "\n".join(prepared.apply(_row_to_xml_dimdata, axis=1))
    return _xml_header_dimdata() + body + _xml_footer()


# ============================================================
# FILTERING LOGIC
# ============================================================

def _filter_stdpumps(df: pd.DataFrame, pn_list_df: pd.DataFrame) -> pd.DataFrame:
    df = df[df["Product_Type"] == "CRN"].copy()

    df["Product_Number"] = df["Product_Number"].astype(str)
    pn_list_df["Product_Number"] = pn_list_df["Product_Number"].astype(str)

    merged = pd.merge(df, pn_list_df, on="Product_Number")
    merged = merged[merged["StdPumps_ID"].notna()]
    return merged


def _filter_dimdata(df: pd.DataFrame, pn_list_df: pd.DataFrame) -> pd.DataFrame:
    df = df[df["Product_Type"] == "CRN"].copy()

    df["Product_Number"] = df["Product_Number"].astype(str)
    pn_list_df["Product_Number"] = pn_list_df["Product_Number"].astype(str)

    merged = pd.merge(df, pn_list_df, on="Product_Number")
    merged = merged[merged["Dim_Data_ID"].notna()]
    return merged


# ============================================================
# DATA PREPARATION
# ============================================================

def _prepare_stdpumps(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["Stages"] = df["Stages"].astype(int)

    df["HP"] = (
        df["Power_hp"]
        .astype(str)
        .str.replace(",", ".", regex=False)
        .astype(float)
    )

    df["Voltage"] = (
        df["Rated_Voltage"].str.split("x").str[1].str.split(" ").str[0]
    )

    df["Family"] = df["Product_Description"].str.split("-").str[0]

    df["Construction"] = df["Material"] + "/" + df["Impeller_Material"]

    df["Lead_Time"] = (
        (df["Lead_Time"].astype(float) / 7)
        .round(0)
        .astype(int)
        .astype(str)
        + " Weeks"
    )

    df.fillna("", inplace=True)
    return df


def _prepare_dimdata(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["Stages"] = df["Stages"].astype(int)

    df.fillna("", inplace=True)
    return df


# ============================================================
# XML ROW BUILDERS
# ============================================================

def _row_to_xml_stdpumps(row) -> str:
    return f"""<instance name="{row['StdPumps_ID']}">
<class>
<ref name="CRN_StdPumps"/>
</class>
<chartype value="doublebyte"/>
<attribute name="ID" type="pointer" value="{row['StdPumps_ID']}"/>
<attribute name="ProductLine" type="text" value="{row['Product_Type']}"/>
<attribute name="SupplierID" type="text" value="{row['Supplier_ID']}"/>
<attribute name="Model" type="text" value="{row['Supplier_ID']}"/>
<attribute name="Stages" type="double" value="{row['Stages']}"/>
<attribute name="HP" type="text" value="{row['HP']}"/>
<attribute name="Frame" type="text" value="{row['Frame']}"/>
<attribute name="SealType" type="text" value="{row['Seal_Type']}"/>
<attribute name="Phase" type="text" value="{row['Phase']}"/>
<attribute name="Voltage" type="text" value="{row['Voltage']}"/>
<attribute name="Weight" type="double" value="{row['Gross_Weight_lb']}"/>
<attribute name="PartNumber" type="text" value="{row['Product_Number']}"/>
<attribute name="ListPrice" type="double" value="{row['List_Price']}"/>
<attribute name="Family" type="text" value="{row['Family']}"/>
<attribute name="Construction" type="text" value="{row['Construction']}"/>
<attribute name="Flanges" type="text" value="{row['Flange']}"/>
<attribute name="FlangeDim" type="text" value="{row['Pipe_Inlet_Size_in']}"/>
<attribute name="FlangeRating" type="text" value="{row['Flange_Rating']}"/>
<attribute name="MtrEnclosure" type="text" value="{row['Enclosure']}"/>
<attribute name="Leadtime" type="text" value="{row['Lead_Time']}"/>
</instance>"""


def _row_to_xml_dimdata(row) -> str:
    return f"""<instance name="{row['Dim_Data_ID']}">
<class>
<ref name="ConTab_Dimensions_CRN"/>
</class>
<chartype value="doublebyte"/>
<attribute name="ID" type="pointer" value="{row['Dim_Data_ID']}"/>
<attribute name="Model" type="text" value="{row['Model_ID']}"/>
<attribute name="Stages" type="double" value="{row['Stages']}"/>
<attribute name="StagesReduced" type="double" value=""/>
<attribute name="SealType" type="text" value="{row['Seal_Type']}"/>
<attribute name="Phase" type="text" value="{row['Phase']}"/>
<attribute name="CRN_Current" type="text" value="{row['CRN_Current']}"/>
<attribute name="Weight" type="double" value="{row['Gross_Weight_lb']}"/>
<attribute name="PartNumber" type="text" value="{row['Product_Number']}"/>
<attribute name="Flanges" type="text" value="{row['Flange']}"/>
<attribute name="FlangeDim" type="text" value="{row['Pipe_Inlet_Size_in']}"/>
<attribute name="FlangeRating" type="text" value="{row['Flange_Rating']}"/>
<attribute name="MtrEnclosure" type="text" value="{row['Enclosure']}"/>
<attribute name="B1" type="double" value="{row['Dim_B1']}"/>
<attribute name="D1" type="double" value="{row['Dim_D1']}"/>
<attribute name="D2" type="double" value="{row['Dim_D2']}"/>
<attribute name="D3" type="double" value="{row['Dim_D3']}"/>
<attribute name="B1_B2" type="double" value="{row['Dim_B1_B2']}"/>
<attribute name="D4" type="double" value="{row['Dim_D4']}"/>
<attribute name="DrawingKey" type="text" value="{row['Drawing']}"/>
<attribute name="ProductGuideURL" type="text" value="{row['Product_Guide_URL']}"/>
<attribute name="BrochureURL" type="text" value="{row['Brochure_URL']}"/>
<attribute name="IOM_URL" type="text" value="{row['IOM_URL']}"/>
<attribute name="ServicePartsURL" type="text" value="{row['Service_Parts_URL']}"/>
<attribute name="ServiceKitURL" type="text" value="{row['Service_Kit_URL']}"/>
</instance>"""


# ============================================================
# XML WRAPPERS
# ============================================================

def _xml_header_stdpumps() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<FirepondSPCDatabase version="3.0">
<controlnode/>
<models/>
<instances>
<class name="CRN_StdPumps">
"""


def _xml_header_dimdata() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<FirepondSPCDatabase version="3.0">
<controlnode/>
<models/>
<instances>
<class name="ConTab_Dimensions_CRN">
"""


def _xml_footer() -> str:
    return """
</class>
</instances>
</FirepondSPCDatabase>"""
