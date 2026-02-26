from typing import Callable, Dict
import pandas as pd

from productsup_xml.parsers import (
    build_autocoupling_xml,
    build_dryhorizontal_xml,
    build_dryvertical_xml,
    build_ringstand_xml,
    build_cr_stdpumps_xml,
    build_cr_dimdata_xml,
    build_cre_stdpumps_xml,
    build_cre_dimdata_xml,
    build_credp_stdpumps_xml,
    build_crie_stdpumps_xml,
    build_crie_dimdata_xml,
    build_crn_stdpumps_xml,
    build_crn_dimdata_xml,
    build_crne_stdpumps_xml,
    build_crne_dimdata_xml,
    build_tpe3_stdpumps_xml,
    build_tpe3_dimdata_xml,
)


PARSER_REGISTRY = {
    "Autocoupling": build_autocoupling_xml,
    "Ringstand": build_ringstand_xml,
    "DryVertical": build_dryvertical_xml,
    "DryHorizontal": build_dryhorizontal_xml,

    "CR_StdPumps": build_cr_stdpumps_xml,
    "CR_Dim_Data": build_cr_dimdata_xml,

    "CRE_StdPumps": build_cre_stdpumps_xml,
    "CRE_Dim_Data": build_cre_dimdata_xml,

    "CRE_DP_StdPumps": build_credp_stdpumps_xml,

    "CRIE_StdPumps": build_crie_stdpumps_xml,
    "CRIE_Dim_Data": build_crie_dimdata_xml,

    "CRN_StdPumps": build_crn_stdpumps_xml,
    "CRN_Dim_Data": build_crn_dimdata_xml,

    "CRNE_StdPumps": build_crne_stdpumps_xml,
    "CRNE_Dim_Data": build_crne_dimdata_xml,

    "TPE3_StdPumps": build_tpe3_stdpumps_xml,
    "TPE3_Dim_Data": build_tpe3_dimdata_xml,
}


def run_pipeline(product_type: str, csv_path: str) -> str:
    df = pd.read_csv(csv_path, encoding="utf-8", sep=",", low_memory=False)
    if product_type not in PARSER_REGISTRY:
        raise ValueError(f"Unknown product type: {product_type}")
    parser = PARSER_REGISTRY[product_type]
    return parser(df)

