import pandas as pd
import numpy as np
import re


# ============================================================
# PUBLIC ENTRYPOINTS
# ============================================================

def build_xml_stdpumps(df: pd.DataFrame, pn_list_df: pd.DataFrame) -> str:
    """
    Build XML for CR Standard Pumps.
    """
    filtered = _filter_stdpumps(df, pn_list_df)
    prepared = _prepare_stdpumps(filtered)
    body = "\n".join(prepared.apply(_row_to_xml_stdpumps, axis=1))
    return _xml_header_stdpumps() + body + _xml_footer()


def build_xml_dimdata(df: pd.DataFrame, pn_list_df: pd.DataFrame) -> str:
    """
    Build XML for CR Dimensional Data.
    """
    filtered = _filter_dimdata(df, pn_list_df)
    prepared = _prepare_dimdata(filtered)
    body = "\n".join(prepared.apply(_row_to_xml_dimdata, axis=1))
    xml = _xml_header_dimdata() + body + _xml_footer()

    # Escape stray ampersands
    regex = re.compile(r"&(?!amp;|lt;|gt;)")
    return regex.sub("&amp;", xml)


# ============================================================
# FILTERING LOGIC
# ============================================================

def _filter_stdpumps(df: pd.DataFrame, pn_list_df: pd.DataFrame) -> pd.DataFrame:
    df = df[df["Product_Type"] == "CR"].copy()

    df["Product_Number"] = df["Product_Number"].astype(str)
    pn_list_df["Product_Number"] = pn_list_df["Product_Number"].astype(str)

    merged = pd.merge(df, pn_list_df, on="Product_Number")
    merged = merged[merged["StdPumps_ID"].notna()]
    return merged


def _filter_dimdata(df: pd.DataFrame, pn_list_df: pd.DataFrame) -> pd.DataFrame:
    df = df[df["Product_Type"] == "CR"].copy()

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

    df["Supplier_ID/Model"] = (
        df["Product_Description"].str[:2]
        + " "
        + df["Product_Description"].str[2:]
        + "-"
        + df["Phase"]
        + "ph"
    )

    df["MechGRP_PumpModel"] = (
        df["Product_Name"].str.split("-").str[0].str.replace("S", "")
    )

    df["Voltage"] = (
        df["Rated_Voltage"].str.split("x").str[1].str.split(" ").str[0]
    )

    df["Construction"] = df["Material"] + "/" + df["Impeller_Material"]
    df["Family"] = df["Product_Name"].str.split("-").str[0]

    df["ConnCode"] = (
        df["Product_Name"].str.split(" ").str[1].str.split("-").str[1]
    )

    conn_code_condi = [
        (df["ConnCode"] == "G"),
        (df["ConnCode"] == "B"),
        (df["ConnCode"] == "FGJ"),
        (df["ConnCode"] == "BN"),
        (df["ConnCode"] == "GJ"),
    ]
    conn_code_value = [
        "ANSI flange",
        "NPT Thread",
        "ANSI flange",
        "NPT Thread",
        "ANSI flange",
    ]

    df["Flanges"] = np.select(conn_code_condi, conn_code_value)
    df.fillna("", inplace=True)
    return df


def _prepare_dimdata(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["Model"] = (
        df["Product_Description"].str[:2]
        + " "
        + df["Product_Description"].str[2:]
        + "-"
        + df["Phase"]
        + "ph"
    )

    df["Stages_Reduced"] = (
        df["Product_Name"].str.split("-").str[2].str[0]
    )
    df["Stages_Reduced"] = (
        pd.to_numeric(df["Stages_Reduced"], errors="coerce")
        .fillna(0)
        .astype(int)
    )

    df["KVA"] = "-"
    df["Phase_Text"] = df["Phase"] + " Phase"

    df["ConnCode"] = (
        df["Product_Name"].str.split(" ").str[1].str.split("-").str[1]
    )

    conn_code_condi = [
        (df["ConnCode"] == "G"),
        (df["ConnCode"] == "B"),
        (df["ConnCode"] == "FGJ"),
        (df["ConnCode"] == "BN"),
        (df["ConnCode"] == "GJ"),
    ]
    conn_code_value = [
        "ANSI flange",
        "NPT Thread",
        "ANSI flange",
        "NPT Thread",
        "ANSI flange",
    ]

    df["Flanges"] = np.select(conn_code_condi, conn_code_value)
    df["CAD"] = df["CAD"].astype(str)
    df.fillna("", inplace=True)
    return df


# ============================================================
# XML ROW BUILDERS
# ============================================================

def _row_to_xml_stdpumps(row) -> str:
    return f"""<instance name="{row['StdPumps_ID']}">
<class>
<ref name="CR_StdPumps"/>
</class>
<chartype value="doublebyte"/>
<attribute name="ID" type="text" value="{row['StdPumps_ID']}"/>
<attribute name="ProductLine" type="text" value="{row['Product_Type']}"/>
<attribute name="SupplierID" type="text" value="{row['Supplier_ID/Model']}"/>
<attribute name="Model" type="text" value="{row['Supplier_ID/Model']}"/>
<attribute name="Stages" type="text" value="{row['Stages']}"/>
<attribute name="MechGRP_PumpModel" type="text" value="{row['MechGRP_PumpModel']}"/>
<attribute name="HP" type="text" value="{row['Power_hp']}"/>
<attribute name="Frame" type="text" value="{row['Frame']}"/>
<attribute name="SealType" type="text" value="{row['Seal_Type']}"/>
<attribute name="Phase" type="text" value="{row['Phase']}"/>
<attribute name="Voltage" type="text" value="{row['Voltage']}"/>
<attribute name="Weight" type="double" value="{row['Gross_Weight_lb']}"/>
<attribute name="PartNumber" type="text" value="{row['Product_Number']}"/>
<attribute name="WEG_PN" type="text" value="{row['Product_Number']}"/>
<attribute name="ListPrice" type="double" value="{row['List_Price']}"/>
<attribute name="Family" type="text" value="{row['Family']}"/>
<attribute name="Construction" type="text" value="{row['Construction']}"/>
<attribute name="Flanges" type="text" value="{row['Flanges']}"/>
<attribute name="FlangeDim" type="text" value="{row['Pipe_Inlet_Size_in']}"/>
<attribute name="FlangeRating" type="text" value="{row['Flange_Rating']}"/>
<attribute name="MtrEnclosure" type="text" value="{row['Enclosure']}"/>
<attribute name="Leadtime" type="text" value="{str(round(row['Lead_Time'] / 7, 0)) + ' Weeks'}"/>
</instance>"""


def _row_to_xml_dimdata(row) -> str:
    return f"""<instance name="{row['Dim_Data_ID']}">
<class>
<ref name="ConTab_Dimensions_CR"/>
</class>
<chartype value="doublebyte"/>
<attribute name="ID" type="text" value="{row['Dim_Data_ID']}"/>
<attribute name="Model" type="text" value="{row['Model']}"/>
<attribute name="HP" type="text" value="{row['Power_hp']}"/>
<attribute name="Stages" type="double" value="{row['Stages']}"/>
<attribute name="StagesReduced" type="double" value="{row['Stages_Reduced']}"/>
<attribute name="SealType" type="text" value="{row['Seal_Type']}"/>
<attribute name="KVA" type="text" value="{row['KVA']}"/>
<attribute name="CR_Current" type="text" value="{row['CR_Current']}"/>
<attribute name="Enclosure" type="text" value="{row['Enclosure']}"/>
<attribute name="Phase" type="double" value="{row['Phase']}"/>
<attribute name="PhaseText" type="text" value="{row['Phase_Text']}"/>
<attribute name="Weight" type="double" value="{row['Gross_Weight_lb']}"/>
<attribute name="PartNumber" type="text" value="{row['Product_Number']}"/>
<attribute name="Flanges" type="text" value="{row['Flanges']}"/>
<attribute name="FlangeDim" type="text" value="{row['Pipe_Inlet_Size_in']}"/>
<attribute name="FlangeRating" type="text" value="{row['Flange_Rating']}"/>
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
<attribute name="CAD" type="text" value="{row['CAD']}"/>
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
<class name="CR_StdPumps">
"""


def _xml_header_dimdata() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<FirepondSPCDatabase version="3.0">
<controlnode/>
<models/>
<instances>
<class name="ConTab_Dimensions_CR">
"""


def _xml_footer() -> str:
    return """
</class>
</instances>
</FirepondSPCDatabase>"""
