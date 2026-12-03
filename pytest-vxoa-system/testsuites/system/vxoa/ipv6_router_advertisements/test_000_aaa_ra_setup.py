import pytest
import time
from tabnanny import verbose

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from conftest import assert_equal


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_000_aaa_ra_setup
]
class Test000AaaRaSetup(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78620: Setup testcase for IPv6 RA.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Configure IPv6 address on lan0 interface.
    """

    def init(self):
        self.spb = self.sps[0]
        self.spb_sess = self.spsession[self.spb['name']]

    def test_000_aaa_ra_setup(self):
        self.step.genStep("Configure IPv6 address on lan0 interface.")
        dep_data = copy.deepcopy(self.spb_init_org_deployment)
        intf1_found = False
        intf2_found = False
        for mode_if in dep_data.get("modeIfs", []):
            if mode_if.get("ifName") == self.ra_intf1:
                for appliance_ip in mode_if.get("applianceIPs", []):
                    appliance_ip["ip"] = self.ipv6_addr[0].split('/')[0]
                    appliance_ip["mask"] = '64'
                    appliance_ip["wanNexthop"] = '::'
                    intf1_found = True
                    break
            if mode_if.get("ifName") == self.ra_intf2:
                for appliance_ip in mode_if.get("applianceIPs", []):
                    appliance_ip["ip"] = self.ipv6_addr[1].split('/')[0]
                    appliance_ip["mask"] = '64'
                    appliance_ip["wanNexthop"] = '::'
                    intf2_found = True
                    break
            if intf1_found and intf2_found:
                break

        self.step.genInfo("Deployment data is: %s" % dep_data)
        appliancePostBySp(RestURL.DEPLOYMENT, dep_data, self.spb)
        time.sleep(60)
