import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_flow_page_changes,
    pytest.mark.test_VRF_flow_page_TC4_lan1_lan1_nondefaultVRF_trf
]
class TestVrfFlowPageNondefaultVRFLan0Lan0Trf(SystemVrfDatapathTemp, TestCase):
    """
    GMS-19695
    Steps:
    Set lan1 interface with nondefault vrf on appliance A and B
    Add a label and firewall zone to lan interfaces on both sides
    Create a route policy to send the traffic to peer through underlay tunnel
    send ping/tcp/udp traffic from tg behind appliance A to tg behind appliance B
    Verify Flows
    author:srajappa
    """
    def init(self):
        self.tg_info = {"src_tg_name": self.tgs_name[2],
                        "dst_tg_name": self.tgs_name[3],
                        "src_tg_ip": self.tgs[2],
                        "dst_tg_ip": self.tgs[3]}

    def test_VRF_flow_page_TC4_lan1_lan1_nondefaultVRF_trf(self):
        underlay_tunnel_name = self.create_route_policies(self.sp1)
        self.sendallTraffic(src=self.tg_info["src_tg_name"], dst=self.tg_info["dst_tg_name"], tcp_ports=self.ports[:1],
                            udp_ports=self.ports[-1:])
        seg_id = self.get_segment_id(segment=self.all_segments[0])
        seg = self.all_segments[0] + " (" + str(seg_id) + ")"
        priority = {"10": ["icmp", 0], "20": ["tcp", self.ports[0]], "30":["udp", self.ports[1]]}
        out=self.GetFlowWithVrfId1(src=self.tg_info["src_tg_ip"], dst=self.tg_info["dst_tg_ip"],port=self.ports[0],netpk=self.nepks[0],protocol="tcp",vrf1=seg_id,vrf2=seg_id)
        out1=self.GetFlowWithVrfId1(src=self.tg_info["src_tg_ip"], dst=self.tg_info["dst_tg_ip"],port=self.ports[1],netpk=self.nepks[1],protocol="udp",vrf1=seg_id,vrf2=seg_id)
        assert_equal(out[0]["General"]["Segments"][0]["Source Segment"],seg)
        assert_equal(out[0]["General"]["Segments"][1]["Dest Segment"], seg)
        assert_equal(out1[0]["General"]["Segments"][0]["Source Segment"], seg)
        assert_equal(out1[0]["General"]["Segments"][1]["Dest Segment"],seg)

    def tearDown(self):
        #delete route policy
        self.abortTraffic()
        self.del_route_policies(self.sp1)