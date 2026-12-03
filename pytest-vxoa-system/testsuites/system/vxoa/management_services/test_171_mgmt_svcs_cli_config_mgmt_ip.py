import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.test_171_mgmt_svcs_cli_config_mgmt_ip
]
class TestMgmtSvcsCliConfigMgmtIp(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-62237: Testcase to verify appliance managment ip, if mgmt ip is none, configure it
    Author: mchavda
    Testplan/Testcase numbers: Code_Coverage.xlsx/word_testplan/26
    Test steps:
    1. Configure mgmt ip using cli command
    2. verify configured mgmt ip using cli commnad
    """
    def test_171_mgmt_svcs_cli_config_mgmt_ip(self):
        self.showMgmtIp(self.sp1['name'])
        out = self.configureMgmtIp(self.sp1['name'], mgmt_ip=self.drive_data["mgmt_ip"][0])
        out1 = self.showMgmtIp(self.sp1['name'])
        # Explicitly we can configure mgmt ip if mgmt interface is not available in appliance.
        # Configure any datapath ip with default vrf can be configured as mgmt ip using cli command.
        # We are configuring ecva-wan0 ip as mgmt ip.
        self.configureMgmtIp(self.sp1['name'], mgmt_ip=self.drive_data["mgmt_ip"][1])
        out2 = self.showMgmtIp(self.sp1['name'])
        assert_true("% An internal error occurred." in out)
        assert_true("Management IP address: <none>" in out1)
        assert_true("Management IP address: %s" % self.drive_data["mgmt_ip"][1] in out2)

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.configureMgmtIp(self.sp1['name'], config=False)
