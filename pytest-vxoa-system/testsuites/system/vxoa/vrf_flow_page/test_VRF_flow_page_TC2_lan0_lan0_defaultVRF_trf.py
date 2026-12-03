import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_flow_page_changes,
    pytest.mark.test_VRF_flow_page_TC2_lan0_lan0_defaultVRF
]
class TestVrfFlowPagedefaultVRFLan0Lan0(SystemVrfDatapathTemp, TestCase):
    """
    GMS-19693
    Steps:
    Set lan0 interface with default vrf on appliance A and B
    send ping/tcp/udp traffic from tg behind appliance A to tg behind appliance B
    Verify Flow in gms with filter segment as default
    author: shankar rajappa
    """
    def init(self):
        self.tg_info = {"src_tg_name":self.tgs_name[0],
                        "dst_tg_name":self.tgs_name[1],
                        "src_tg_ip":self.tgs[0],
                        "dst_tg_ip":self.tgs[1]}

    def test_VRF_flow_page_TC2_lan0_lan0_defaultVRF(self):
        underlay_tunnel_name = self.create_route_policies(self.sp1)
        src_seg_id = self.get_segment_id(segment='Default')
        dst_seg_id = self.get_segment_id(segment='Default')
        self.sendallTraffic(src=self.tg_info["src_tg_name"], dst=self.tg_info["dst_tg_name"], tcp_ports=self.ports[:1],
                            udp_ports=self.ports[-1:])
        out=self.GetFlowWithVrfId1(src=self.tg_info["src_tg_ip"], dst=self.tg_info["dst_tg_ip"],port=self.ports[:1],netpk=self.nepks[0],protocol="tcp",vrf1=src_seg_id,vrf2=src_seg_id)
        out1=self.GetFlowWithVrfId1(src=self.tg_info["src_tg_ip"], dst=self.tg_info["dst_tg_ip"],port=self.ports[:1],netpk=self.nepks[1],protocol="tcp",vrf1=src_seg_id,vrf2=src_seg_id)
        assert_equal(out[0]["General"]["Segments"][0]["Source Segment"],"Default (0)")
        assert_equal(out1[0]["General"]["Segments"][1]["Dest Segment"],"Default (0)")

    def tearDown(self):
        #delete route policy
        self.abortTraffic()
        self.del_route_policies(self.sp1)