import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc21_dscpmarking_override_63_rules
]
class TestDSCPMarking63Rules(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-60005: Testcase to Verify 63 rules can be added per interface/labels.
    author: rbaranwal
    """

    def init(self):
        self.existing_dscp = 'af11'
        self.new_dscp = 'cs6'

    def test_tc21_dscpmarking_override_63_rules(self):
        dscp_override_data = {self.wan_int:[]}
        count=10
        for index in range(1, 64):
            dscp_override_data[self.wan_int].append({
                "priority": count,
                "fromDscp": str(index),
                "toDscp": str(index-1),
                "enable": True,
                "comment": "",
                "ifname": self.wan_int
            })
            count = count + 1
        appliancePostBySp(RestURL.DSCP_OVERRIDE, dscp_override_data, self.sp1)

        dscp_get_data = self.getDSCPOverride(sp=self.sp1)
        dscp_rules = dscp_get_data[self.wan_int]
        assert_equal(len(dscp_rules), 63, "ERROR: 63 rules could not be retrieved after adding")
        for index in range(0, len(dscp_rules)):
            assert_equal(dscp_rules[index]['fromDscp'], str(index+1), "Exp: %s, Actual: %s \nRule fromDscp mismatch for dscp override rule" % (index, dscp_rules[index]['fromDscp']))

        self.deleteDSCPOverride()

        dscp_override_data = {self.wan_label: []}
        count = 10
        for index in range(1, 64):
            dscp_override_data[self.wan_label].append({
                "priority": count,
                "fromDscp": str(index),
                "toDscp": str(index - 1),
                "enable": True,
                "comment": "",
                "ifname": self.wan_label
            })
            count = count + 1
        appliancePostBySp(RestURL.DSCP_OVERRIDE, dscp_override_data, self.sp1)

        dscp_get_data = self.getDSCPOverride(sp=self.sp1)
        dscp_rules = dscp_get_data[self.wan_label]
        assert_equal(len(dscp_rules), 63, "ERROR: 63 rules could not be retrieved after adding")
        for index in range(0, len(dscp_rules)):
            assert_equal(dscp_rules[index]['fromDscp'], str(index + 1),
                         "Exp: %s, Actual: %s \nRule fromDscp mismatch for dscp override rule" % (
                         index, dscp_rules[index]['fromDscp']))

        logging.info("Test Completed")

    def tearDown(self):
        self.stophping3(self.tg_client)
        self.cleanupFiles()
        self.deleteDSCPOverride()
