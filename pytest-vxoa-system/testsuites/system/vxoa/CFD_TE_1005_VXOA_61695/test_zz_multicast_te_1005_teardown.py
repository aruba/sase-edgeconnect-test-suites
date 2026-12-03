import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *


pytestmark = [
    pytest.mark.test_multicast_te_1005,
    pytest.mark.test_zz_multicast_te_1005_teardown
]
class TestZzMulticastTe1005Teardown(SystemVxoaMulticastTe1005Temp, TestCase):
    """
    Testcase to teardown the config for multicast TE-1005 testcases
    CFD - VXOA-61695, TE-1005
    1. UnConfigure route policy,
    2. Enable Enforce Overlay
    3. Unconfigure Multicast
    4. Disable multicast
    5. Remove Loopback
    6. 
    Features covered: Multicast group filtering, PIM, IGMP, Multicast, Address group
    author: bharath.g-m
    """

    def init(self):
        self.tCli = TunnelsCli()
        self.loopbackint = self.drive_data['loopbacks'][0]
        loopbackipmask = self.drive_data['loopbacks'][1]
        self.loopbackip = loopbackipmask.split("/")[0]
        self.loopbackmask = loopbackipmask.split("/")[1]
        self.loopbackzone = self.drive_data['loopbacks'][2]

    def test_zz_multicast_te_1005_teardown(self):
        # Configure route policy on RP
        self.step.genStep("UnConfigure route policy")
        self.step.genStep('remove configured policy')
        self.spsessions[1].execute("no route-map map1 10")
        # Enable Enforce Overlay on RP
        json_data = applianceGetBySp(RestURL.SYSTEM, self.sps[1])
        json_data['enforce_overlay']= True
        appliancePostBySp(RestURL.SYSTEM, json_data, self.sps[1])
        #
        self.unconfig_multicast(sp=self.sps[0], rp=self.loopbackip, intf_list=["lan2", "wan0"])
        self.unconfig_multicast(sp=self.sps[1], rp=self.loopbackip, intf_list=["lan0", "wan0"])
        self.unconfig_multicast(sp=self.sps[2], rp=self.loopbackip, intf_list=["lan0", "wan0"])
        self.enable_multicast(sps=self.sps, enable=False)
        self.remove_loopback(sps=[self.sps[1], self.sps[2]], interface=self.loopbackint)
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.spsessions[2].execute("pim interface lan0 dr-priority 1")
        # Add route on TG
        self.tgs[1]['tgsess'].execute("ip route del %s/32 via %s" %(self.mcast_group, self.tb_params['ecve-lan0-ip']))



