"""
Parser entrypoints for all product-line XML builders.
Each parser module exposes clean build_xml_* functions.
"""

from .autocoupling import build_xml as build_autocoupling_xml
from .dryhorizontal import build_xml as build_dryhorizontal_xml
from .dryvertical import build_xml as build_dryvertical_xml
from .ringstand import build_xml as build_ringstand_xml

from .cr import build_xml_stdpumps as build_cr_stdpumps_xml
from .cr import build_xml_dimdata as build_cr_dimdata_xml

from .cre import build_xml_stdpumps as build_cre_stdpumps_xml
from .cre import build_xml_dimdata as build_cre_dimdata_xml

from .cre_dp import build_xml_stdpumps as build_credp_stdpumps_xml

from .crie import build_xml_stdpumps as build_crie_stdpumps_xml
from .crie import build_xml_dimdata as build_crie_dimdata_xml

from .crn import build_xml_stdpumps as build_crn_stdpumps_xml
from .crn import build_xml_dimdata as build_crn_dimdata_xml

from .crne import build_xml_stdpumps as build_crne_stdpumps_xml
from .crne import build_xml_dimdata as build_crne_dimdata_xml

from .tpe3 import build_xml_stdpumps as build_tpe3_stdpumps_xml
from .tpe3 import build_xml_dimdata as build_tpe3_dimdata_xml


__all__ = [
    # SL/SE dimensional parsers
    "build_autocoupling_xml",
    "build_dryhorizontal_xml",
    "build_dryvertical_xml",
    "build_ringstand_xml",

    # CR family
    "build_cr_stdpumps_xml",
    "build_cr_dimdata_xml",

    # CRE family
    "build_cre_stdpumps_xml",
    "build_cre_dimdata_xml",

    # CRE-DP
    "build_credp_stdpumps_xml",
    "build_credp_dimdata_xml",

    # CRIE
    "build_crie_stdpumps_xml",
    "build_crie_dimdata_xml",

    # CRN
    "build_crn_stdpumps_xml",
    "build_crn_dimdata_xml",

    # CRNE
    "build_crne_stdpumps_xml",
    "build_crne_dimdata_xml",

    # TPE3
    "build_tpe3_stdpumps_xml",
    "build_tpe3_dimdata_xml",
]
