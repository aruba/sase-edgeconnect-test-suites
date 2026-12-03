import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.networking_hair_pinning_with_vrf,
    pytest.mark.test_tc01_internal_hair_pinning_with_vrf_inline_router
]
class TestTc01InternalHairPinningWithVrfInlineRouter(SystemVxoaHairPinningWithVrfTemp, SystemVxoaHairPinningTemp, SystemVxoaVRFTemp, TestCase):
    """
    VXOA-59722 : test_tc01_internal_hair_pinning_with_vrf_inline_router
    1. Clear network memory
    2. Send Traffic from TGA to TGB
    3. Check the flows to see the hairpin flows on the HUB
    4. Added traceroute verification step to verify TE-593 VXOA-46422 CFD (WAN Tunnel to WAN Tunnel hairpin is not working properly, instead hitting the core switch at the hub site)
    author: bharath.g-m
    """

    def init(self):

        # tunnels count
        self.tunnels_count = [1,1,2]
        # default port testing
        self.ports = [['0'],['2153'],['5001']]
        # expected flow go through tunnel
        self.exp_flows = 2
        # sometime outbound tunnel is 'None' for iperf return
        self.exp_tn = ['to_autovrfhp-ecvb_hairpin_vrf', 'to_autovrfhp-ecva_hairpin_vrf', 'None']

    def test_tc01_internal_hair_pinning_with_vrf_inline_router(self):
        # erase network memory
        self.systemNetworkMemoryErase()
        # send and verify flow
        self.sendAndVerifyFlow(svrf="Default", dvrf="Default")
        self.verify_traceroute(self.tgs[1])

    def verify_traceroute(self,tg):
        """ Added traceroute verification step to verify TE-593 VXOA-46422 CFD (WAN Tunnel to WAN Tunnel hairpin)"""
        output=tg["tgsess"].execute("traceroute %s" % self.tb_para["tga1-eth1"])
        #traceroute tries 30 max request ['tgsess']
        logger.info(output)
        self.step.genStep('verifying traceroute output destination reachable')
        assert_true("30  * * *" not in output)


    def tearDown(self):
        try:
            self.step.genStep('Stop flow')
            pingAbort(self.tgs[0])
            pingAbort(self.tgs[1])
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            self.step.genStep('Close all sessions.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
