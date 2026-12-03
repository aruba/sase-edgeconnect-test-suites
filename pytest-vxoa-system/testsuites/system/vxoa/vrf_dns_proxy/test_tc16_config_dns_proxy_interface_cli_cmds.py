import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_dns_proxy,
    pytest.mark.test_tc16_config_dns_proxy_interface_cli_cmds,
    pytest.mark.skip()
]
class TestVrfConfigDnsProxyInterfaceCliCmds(SystemVxoaVrfDNSProxyTemp, TestCase):
    """
    VXOA-62241: Testcase for config dns proxy interface using cli cmds
    Author: mchavda
    Testplan/Testcase numbers: Code_Coverage.xlsx/Word testplan/28
    Test steps:
    1. add two loop back interfaces(lo0 and lo1)
    2. enable dns proxy
    3. Configure dns proxy interface lo0 and verify output
    4. Configure invalid dns proxy interface lan0 and verify output
    5. Delete loopback interface and disable dns-proxy in teardown
    """
    def init(self):
        self.loopback1intf = self.drive_data['loopback1'][0]
        loopback1ipmask = self.drive_data['loopback1'][1]
        self.loopback1ip = loopback1ipmask.split("/")[0]
        self.loopback1mask = loopback1ipmask.split("/")[1]

        self.loopback2intf = self.drive_data['loopback2'][0]
        loopback2ipmask = self.drive_data['loopback2'][1]
        self.loopback2ip = loopback2ipmask.split("/")[0]
        self.loopback2mask = loopback2ipmask.split("/")[1]

    def test_tc16_config_dns_proxy_interface_cli_cmds(self):
        self.step.genStep("Configure DNS proxy interface")
        loopback_data = {
            self.loopback1intf: {
                "admin": True,
                "ipaddr": self.loopback1ip,
                "nmask": self.loopback1mask,
                "label": "",
                "vrf_id": "0",
                "zone": 0},
            self.loopback2intf: {
                "admin": True,
                "ipaddr": self.loopback2ip,
                "nmask": self.loopback2mask,
                "label": "",
                "vrf_id": "0",
                "zone": 0},
        }
        self.addloopback(sps=[self.sp1], multiple=True, loopback_data=loopback_data)

        self.allspsessions[0].execute("dns-proxy enable")
        out1 = self.allspsessions[0].execute("dns-proxy interface lo0")
        out2 = self.allspsessions[0].execute("dns-proxy interface lan0")
        assert_true("dns-proxy interface lo0" in out1)
        assert_true("dns-proxy interface lan0" in out2)

    def tearDown(self):
        try:
            self.step.genStep("Restore settings as part of Tear down process.")
            self.deleteLoopback(sp=self.sp1, interfaces=[self.loopback1intf, self.loopback2intf])
            self.allspsessions[0].execute("dns-proxy disable")
            self.resetFlows()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
