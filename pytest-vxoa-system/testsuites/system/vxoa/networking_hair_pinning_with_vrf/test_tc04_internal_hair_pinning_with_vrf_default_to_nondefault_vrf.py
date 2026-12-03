import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.networking_hair_pinning_with_vrf,
    pytest.mark.test_tc04_internal_hair_pinning_with_vrf_default_to_nondefault_vrf
]
class TestTc04InternalHairPinningWithVrfDefaultToNondefaultVrf(SystemVxoaHairPinningWithVrfTemp, SystemVxoaHairPinningTemp, SystemVxoaVRFTemp, TestCase):
    """
    VXOA-59725 : test_tc04_internal_hair_pinning_with_vrf_default_to_nondefault_vrf
    1. Configure vrf default segment on one side and non-default(Blue) segment on the other
    2. Configure DNAT for inter-segment traffic allow
    3. Send Traffic from TGA to TGB
    4. Check the flows to see the hairpin flows on the HUB
    5. Check the vrf on the flow from the source segment to Destination segment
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


    def test_tc04_internal_hair_pinning_with_vrf_default_to_nondefault_vrf(self):
        self.get_zone_id_vrf(segment_name="Blue")
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True,
                                           interfaces=[self.drive_data["apply_vrf_interface"][1],
                                                       self.drive_data["apply_vrf_interface"][0]], labels=None, fwmodes=None, vrfs=["Default", "Default"],
                                           zones=["Default", "Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True,
                                           interfaces=[self.drive_data["apply_vrf_interface"][1],
                                                       self.drive_data["apply_vrf_interface"][0]], labels=None, fwmodes=None, vrfs=["Blue", "Blue"],
                                           zones=["Default", "Default"])
        self.addIntersegment_DNAT(src_segment="Default", dst_segment="Blue", dst_ip=self.tgs[1]['datapath_ip'] + "/32")
        self.addIntersegment_DNAT(src_segment="Blue", dst_segment="Default", dst_ip=self.tgs[0]['datapath_ip'] + "/32")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="Default",
                                   dst_segment="Blue", action="allow")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="Blue",
                                   dst_segment="Default", action="allow")

        # erase network memory
        self.systemNetworkMemoryErase()
        # send and verify flow
        self.sendAndVerifyFlow(svrf="Default", dvrf="Blue")

    def tearDown(self):
        try:
            self.step.genStep('Stop flow')
            pingAbort(self.tgs[0])
            pingAbort(self.tgs[1])
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            self.deleteIntersegment_DNAT(segment="Default")
            self.deleteIntersegment_DNAT(segment="Blue")
            self.step.genStep('Close all sessions.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)