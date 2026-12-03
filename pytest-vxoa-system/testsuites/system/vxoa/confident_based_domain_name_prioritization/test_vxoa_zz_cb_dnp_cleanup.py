import pytest
"""
test_vxoa_zz_cb_dnp_cleanup
"""
from api.common.apmgm_dependency import *

from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cb_domain_name_prioritization,
    pytest.mark.test_vxoa_zz_cb_dnp_cleanup
]
class test_vxoa_zz_cb_dnp_cleanup(SystemConfidenceBasedDNSPrioritizationTemp, TestCase):
    """
    Cleanup for Confidence Based Domain Name Prioritization testcases.
    author: Nithya Veluswamy
    Category/group: DNS
    Feature:Confidence Based Domsin Name Prioritization
    Supported version: <redacted-ip>

    Steps:
        1. Remove & Delete BIO - Catchall
    """

    def test_vxoa_zz_cb_dnp_cleanup(self):
        """ Cleanup for Confidence Based Domain Name Prioritization testcases."""
        self.step.genStep("######### Remove & Delete BIO ###################")
        self.removeBIO()
