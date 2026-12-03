import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_datapath,
    pytest.mark.test_VRF_datapath_TC37_vlans_nondefaultVRF_auto_opt_trf
]
class TestVrfDatapathNondefaultVRFVLan0VLan1AutoOpt(SystemVrfDatapathTemp, TestCase):
    """
    VXOA-56501
    Steps:
    Set vlan0 created on lan0,vlan1 created on lan1 interfaces with non default vrf on appliance A (INTRA VRF)
    add label and firewall zone to interfaces.
    Create auto-opt policy to match, icmp,tcp,udp.
    send and verify flows.
    author: D.Daneswari
    """
    def init(self):
        self.default_list = ["Default", "Default", "Default"]
        self.params = {
            "appliance":self.sp1,
            self.appA_lan_ifaces[0]:[
                {
                "vrf": self.all_segments[0],  # Red
                "zone": self.default_list[0],
                "label": self.all_lan_labels[0],
                "ip": self.lan0_subiface_ip[0],  # spa lan0 sub ifcae ip
                "vlan":self.lan0_vlan[0]
                }],
            self.appA_lan_ifaces[1]:[
                {
                    "vrf": self.all_segments[0],  #Red
                    "zone": self.default_list[1],
                    "label": self.all_lan_labels[1],
                    "ip": self.lan1_subiface_ip[0],  # spa lan1 sub iface ip
                    "vlan":self.lan1_vlan[0]
                }],
        }
    def test_VRF_datapath_TC37_vlans_nondefaultVRF_auto_opt_trf(self):
        self.update_deployment_profile_vrf(self.sp1, label_update=True, interfaces=self.appA_lan_ifaces, vrfs=[self.all_segments[0], self.all_segments[0], self.all_segments[1]],
                                           zones=self.default_list, labels = self.all_lan_labels)
        self.add_sub_interface(self.sp1,self.appA_lan_ifaces[0], self.lan0_subiface_ip[0], vlan=self.lan0_vlan[0],update_dep=self.params[self.appA_lan_ifaces[0]][0].copy()) #without copy zones getting updated inside update_deplyoment profile
        self.add_sub_interface(self.sp1,self.appA_lan_ifaces[1], self.lan1_subiface_ip[0], vlan=self.lan1_vlan[0],update_dep=self.params[self.appA_lan_ifaces[1]][0].copy())

        self.create_auto_opt_route_policies(self.sp1)

        self.sendallTraffic(src=self.tgs_name[0], dst=self.tgs_name[2], tcp_ports=self.ports[:1],
                            udp_ports=self.ports[-1:])
        seg_id = self.get_segment_id(segment=self.all_segments[0])
        seg = self.all_segments[0] + " (" + str(seg_id) + ")"
        priority = {"10": ["icmp", 0], "20": ["tcp", self.ports[0]], "30":["udp", self.ports[1]]}
        for rule_id,proto_port in list(priority.items()):
            expected_flow_details_sp1 = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': seg
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': seg
             },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Map Name',
             'value': 'map1'
            },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Priority in Map',
             'value': rule_id
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': proto_port[0]  #tcp,udp,icmp
             }
            ]
            self.step.genStep("Verify Flow for %s"%proto_port[0])
            assert_true(self.verifyFlowDetail(src_ip=self.tgs[0], dst_ip=self.tgs[2], sp=self.sp1, port=proto_port[1], multiple_details=True, expected_flow_details=expected_flow_details_sp1))

    def tearDown(self):
        self.abortTraffic()
        self.del_sub_interface(self.sp1, self.appA_lan_ifaces[0], self.lan0_subiface_ip[0], self.lan0_vlan[0])
        self.del_sub_interface(self.sp1, self.appA_lan_ifaces[1], self.lan1_subiface_ip[0], self.lan1_vlan[0])
        #Revert back to Default, red, green
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.appA_lan_ifaces,
                                           vrfs=["Default", self.all_segments[0], self.all_segments[1]], zones=self.default_list)
        self.del_auto_opt_route_policies(self.sp1)