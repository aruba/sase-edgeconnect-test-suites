import pytest
"""
test_vxoa_tc05_cb_dnp_verify_conf_value_change_without_affecting_existing_flows
"""
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cb_domain_name_prioritization,
    pytest.mark.test_vxoa_tc06_cb_dnp_verify_src_ip_based_learning_disabled
]
class test_vxoa_tc06_cb_dnp_verify_src_ip_based_learning_disabled(SystemConfidenceBasedDNSPrioritizationTemp, TestCase):
    """
    Verify Source-Ip based learning is disabled when confidence based mapping is enabled
    author: Nithya Veluswamy
    Category/group: DNS
    Feature:Confidence Based Domsin Name Prioritization
    Supported version: <redacted-ip>

    Steps:
    1. Disable DNS CB Cache
    2. Verify Src-ip based DNS Caching is disabled
    3. Enable src-ip based Caching
    4. Verify Src-ip based DNS Caching is Enabled
    5. Enable DNS CB Cache
    6. Verify Src-ip based DNS Caching is disabled
    7. Verify CB Cache is Enabled

    # Modifying Testcase because of behavior change Tracked on Bug; VXOA-71435
    """

    def test_vxoa_tc06_cb_dnp_verify_src_ip_based_learning_disabled(self):
        """Verify Source-Ip based learning is disabled when confidence based mapping is enabled"""
        self.step.genStep("############## Disable DNS CB Cache ##############")
        self.spsessions[2].execute("dns cache cbcache disable")

        self.step.genStep("############### Verify if src ip based DNS Cacheing is enabled ##############")
        op1 = self.spsessions[2].execute("show dns cache")
        assert_true(re.search("DNS cache src-ip based entries creation: disabled", op1))

        self.step.genStep("############### Enable DNS CB Cache ##############")
        self.spsessions[2].execute("dns cache src-ip enable")

        self.step.genStep("############### Verify if src ip based DNS caching is disabled ##############")
        op1 = self.spsessions[2].execute("show dns cache")
        assert_true(re.search("DNS cache src-ip based entries creation: enabled", op1))

        self.step.genStep("############### Enable DNS CB Cache ##############")
        self.spsessions[2].execute("dns cache cbcache enable")

        self.step.genStep("############### Verify if src ip based DNS caching is disabled ##############")
        op1 = self.spsessions[2].execute("show dns cache")
        assert_true(re.search("DNS cache src-ip based entries creation: disabled", op1))
        assert_true(re.search("Domain confidence based DNS cache mgmt: enabled", op1))

    def tearDown_case(self):
        """ Testcase Teardown"""
        self.step.genInfo("Teardown started")
