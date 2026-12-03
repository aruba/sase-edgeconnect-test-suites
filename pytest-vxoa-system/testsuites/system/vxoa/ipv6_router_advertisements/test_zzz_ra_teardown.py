import pytest
import time
from tabnanny import verbose

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from conftest import assert_equal


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_zzz_ra_teardown
]
class Test000AaaRaTeardown(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78648: Teardown testcase for IPv6 RA.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Restore the lan0 IP address.
    """

    def init(self):
        self.spb = self.sps[0]
        self.spb_sess = self.spsession[self.spb['name']]

    def test_zzz_ra_teardown(self):
        self.step.genStep("Restore the lan0 & lan1 IP addresses with %s & %s." % (self.spb_lan0_ip, self.spb_lan1_ip))
        dep_data = copy.deepcopy(self.spb_init_org_deployment)
        intf1_found = False
        intf2_found = False
        for mode_if in dep_data.get("modeIfs", []):
            if mode_if.get("ifName") == self.ra_intf1:
                for appliance_ip in mode_if.get("applianceIPs", []):
                    appliance_ip["ip"] = self.spb_lan0_ip
                    appliance_ip["mask"] = '24'
                    appliance_ip["wanNexthop"] = '0.0.0.0'
                    intf1_found = True
                    break
            if mode_if.get("ifName") == self.ra_intf2:
                for appliance_ip in mode_if.get("applianceIPs", []):
                    appliance_ip["ip"] = self.spb_lan1_ip
                    appliance_ip["mask"] = '24'
                    appliance_ip["wanNexthop"] = '0.0.0.0'
                    intf2_found = True
                    break
            if intf1_found and intf2_found:
                break
        self.step.genInfo("Deployment data is: %s" % dep_data)
        appliancePostBySp(RestURL.DEPLOYMENT, dep_data, self.spb)
        time.sleep(60)
