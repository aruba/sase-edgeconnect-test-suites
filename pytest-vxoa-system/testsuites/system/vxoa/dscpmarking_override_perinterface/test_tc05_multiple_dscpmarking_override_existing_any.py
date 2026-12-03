import pytest
import logging

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc05_multiple_dscpmarking_override_existing_any
]
class TestMultipleDSCPExisting(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-59991: Testcase to Verify more than one 'any' existing value for an interface cannot be configured
    and Verify that configuration with specific existing value with lower priority than
    'any' rule should not be allowed.
    author: rbaranwal
    """

    def init(self):
        self.existing_dscp = 'af11'
        self.new_dscp = 'cs6'

    def test_tc05_multiple_dscpmarking_override_existing_any(self):
        dscp_data = {
            self.wan_int: [
                {
                "priority": 10,
                "fromDscp": 'any',
                "toDscp": 'cs6',
                "enable": True,
                "comment": "",
                "ifname": self.wan_int
                },
                {
                    "priority": 20,
                    "fromDscp": 'any',
                    "toDscp": 'cs2',
                    "enable": True,
                    "comment": "",
                    "ifname": self.wan_int
                }]
        }
        try:
            appliancePostBySp(RestURL.DSCP_OVERRIDE, dscp_data, self.sp1)
            assert False, "ERROR: more than one 'any' existing value for an interface should not be configured"
        except Exception as e:
            assert_true(e.code == 500, "Configuration should fail with HTTP error code 500")
            self.step.genInfo("Successfully verified that more than one 'any' existing value can not be configured on appliance")

        dscp_data = {
            self.wan_int: [
                {
                    "priority": 10,
                    "fromDscp": 'any',
                    "toDscp": 'cs6',
                    "enable": True,
                    "comment": "",
                    "ifname": self.wan_int
                },
                {
                    "priority": 20,
                    "fromDscp": 'af11',
                    "toDscp": 'cs2',
                    "enable": True,
                    "comment": "",
                    "ifname": self.wan_int
                }]
        }
        try:
            appliancePostBySp(RestURL.DSCP_OVERRIDE, dscp_data, self.sp1)
            assert False, "ERROR: configuration with specific existing value with lower priority than 'any' rule should not be allowed"
        except Exception as e:
            assert_true(e.code == 500, "Configuration should have failed with HTTP error code 500, instead it was successful")
            self.step.genInfo("Successfully verified that existing value with lower priority than 'any' rule can not be configured on appliance")

    def tearDown(self):
        self.deleteDSCPOverride()
