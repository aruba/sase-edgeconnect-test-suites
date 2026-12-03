import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
# from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp
from templates.vxoa.system_vrf_packet_flow_temp import SystemVrfPacketFlowTemp

pytestmark = [
    pytest.mark.test_seg_disable_with_old_zbf,
    pytest.mark.pf_seg_dis_old_zbf_l2w,
    pytest.mark.pf_seg_dis_old_zbf_l2w_ext,
    pytest.mark.pf_seg_dis_old_zbf_w2l,
    pytest.mark.test_zz_vrf_packet_flow_teardown
]
class TestVrfPacketFlowTeardown(SystemVrfPacketFlowTemp, TestCase):
    """
    VXOA-68985: Testcase to clear configuration for packet flow.
    Test steps:
    2. Delete segment
    3. Disable VRF
    4. Remove BIO
    5. Delete non default zone (Trust, Untrust)
    6. Enable new firewall zoning
    7. Configure VRRP
    Category/group: test_seg_disable_with_old_zbf, pf_seg_dis_old_zbf_l2w, pf_seg_dis_old_zbf_l2w_ext, pf_seg_dis_old_zbf_w2l
    Supported VXOA version: 9.0.x
    author: mhavda
    Feature: Packet flow - 9.0 segmentation disable with old ZBF
    """

    def init(self):
        self.zones = [self.trust_zone, self.untrust_zone]

    def test_zz_vrf_packet_flow_teardown(self):
        self.delete_segments()
        self.disable_vrf()
        self.gmsrest.removeApplyOverlay()
        self.delete_zones(self.zones)
        self.enable_e2e_zbf(enable=True)
        self.configVRRPByRest(sps=self.HA_appliances)

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
