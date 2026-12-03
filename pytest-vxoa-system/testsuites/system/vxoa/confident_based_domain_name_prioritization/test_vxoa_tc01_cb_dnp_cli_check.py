import pytest
"""
test_vxoa_tc01_cb_dnp_cli_check
"""
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cb_domain_name_prioritization,
    pytest.mark.test_vxoa_tc01_cb_dnp_cli_check
]
class test_vxoa_tc01_cb_dnp_cli_check(SystemConfidenceBasedDNSPrioritizationTemp, TestCase):
    """
    Confidence Based Domain Name Prioritization Enable/Disable CLI Verification and
    "show dns cbcache" Verification
    author: Nithya Veluswamy
    Category/group: DNS
    Feature:Confidence Based Domsin Name Prioritization
    Supported version: <redacted-ip>

    Steps:
    1. Verify if Confidence Based Cache is enabled by default
    2. Disable the CBDNP Feature
    3. Verify if Confidence Based Cache is Disabled
    4. Enable Confidence Based Cache
    5. Verify if Confidence Based Cache is Enabled Back

    """

    def test_vxoa_tc01_cb_dnp_cli_check(self):
        """Confidence Based Domain Name Prioritization Enable/Disable CLI Verification and
        "show dns cbcache" Verification"""
        self.step.genStep(" ############################# Verify if Confidence Based Cache is "
                          "enabled by default #############################")

        self.verifyCBcache(spsession=self.spsessions[2], exp_value="enabled")
        self.step.genStep(" ############################# Disable the CBDNP Feature  ##########"
                          "###################")
        self.spsessions[2].execute("dns cache cbcache disable")
        self.step.genStep("############################# Verify if Confidence Based Cache is "
                          "Disabled #############################")
        self.verifyCBcache(spsession=self.spsessions[2], exp_value="disabled")
        self.step.genStep("############################# Enable Confidence Based Cache ########"
                          "#####################")
        self.spsessions[2].execute("dns cache cbcache enable")
        self.step.genStep("############################# Verify if Confidence Based Cache is "
                          "Enabled Back #############################")
        self.verifyCBcache(spsession=self.spsessions[2], exp_value="enabled")
