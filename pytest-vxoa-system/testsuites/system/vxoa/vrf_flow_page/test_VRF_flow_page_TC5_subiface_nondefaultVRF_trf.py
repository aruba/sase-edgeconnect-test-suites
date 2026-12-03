import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_flow_page_changes,
    pytest.mark.test_VRF_flow_page_TC5_subiface_nondefaultVRF_trf
]
class TestVrfFlowPagenondefaultVRFVSubifaceTrf(SystemVrfDatapathTemp, TestCase):
    """
    GMS-19696
    Steps:
    add subinetrface without vlan to lan1 on both the appliances
    Set subinterface with nondefault vrf on appliance A and B
    Create a route policy to send the traffic to peer through underlay tunnel
    send ping/tcp/udp traffic from tg behind appliance A to tg behind appliance B
    Verify Flow
    author: srajappa
    """
    def init(self):
        self.default_list = ["Default", "Default"]
        self.appA_params = {
            "appliance":self.sp1,
           # "lan1":[
            self.appA_lan_ifaces[1]:[
                {
                "vrf":self.all_segments[0],
                "zone": self.default_list[0],
                "label": self.all_lan_labels[1],
                "ip": self.lan1_subiface_ip[0]   # spa lan1 sub ifcae ip
            }]
        }
        self.appB_params = {
            "appliance": self.sp2,
            # "lan1":[
            self.appB_lan_ifaces[1]: [
                {
                    "vrf": self.all_segments[0],
                    "zone": self.default_list[0],
                    "label": self.all_lan_labels[1],
                    "ip": self.lan1_subiface_ip[1]  ## spb lan1 sub ifcae ip
                }]
        }
    def test_VRF_flow_page_TC5_subiface_nondefaultVRF_trf(self):
        self.add_sub_interface(self.sp1,self.appA_lan_ifaces[1], self.lan1_subiface_ip[0],update_dep=self.appA_params[self.appA_lan_ifaces[1]][0].copy())
        self.add_sub_interface(self.sp2,self.appB_lan_ifaces[1], self.lan1_subiface_ip[1],update_dep=self.appB_params[self.appB_lan_ifaces[1]][0].copy())
        underlay_tunnel_name = self.create_route_policies(self.sp1)
        self.sendallTraffic(src=self.tgs_name[2], dst=self.tgs_name[3], tcp_ports=self.ports[:1],
                            udp_ports=self.ports[-1:])
        seg_id = self.get_segment_id(segment=self.all_segments[0])
        seg = self.all_segments[0] + " (" + str(seg_id) + ")"
        priority = {"10": ["icmp", 0], "20": ["tcp", self.ports[0]], "30":["udp", self.ports[1]]}
        for rule_id,proto_port in list(priority.items()):
            self.step.genStep("Verify Flow for %s"%proto_port[0])
            out = self.GetFlowWithVrfId1(src=self.tgs[2], dst=self.tgs[3],port=proto_port[1],netpk=self.nepks[0], protocol="tcp", vrf1=seg_id,vrf2=seg_id)
            out1 = self.GetFlowWithVrfId1(src=self.tgs[2], dst=self.tgs[3],port=proto_port[1], netpk=self.nepks[1], protocol="udp", vrf1=seg_id,vrf2=seg_id)
            assert_equal(out[0]["General"]["Segments"][0]["Source Segment"], seg)
            assert_equal(out[0]["General"]["Segments"][1]["Dest Segment"], seg)
            assert_equal(out1[0]["General"]["Segments"][0]["Source Segment"], seg)
            assert_equal(out1[0]["General"]["Segments"][1]["Dest Segment"], seg)

    def tearDown(self):
        #delete route policy
        self.abortTraffic()
        self.del_route_policies(self.sp1)
        self.del_sub_interface(self.sp1, self.appA_lan_ifaces[1], self.lan1_subiface_ip[0])
        self.del_sub_interface(self.sp2, self.appB_lan_ifaces[1], self.lan1_subiface_ip[1])