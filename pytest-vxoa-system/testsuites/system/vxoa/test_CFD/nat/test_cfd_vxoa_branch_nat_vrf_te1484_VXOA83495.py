import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_NAT_TE827_temp import SystemVxoaNATTE827Temp

pytestmark = [
    pytest.mark.test_cfd_vxoa_nat,
    pytest.mark.test_cfd_vxoa_branch_nat_vrf_te1484_VXOA83495
]
class TestCfdVxoaBranchNatVRFTe1484VXOA83495(SystemVxoaNATTE827Temp, TestCase):
    """
    Automation for (VXOA-83495) Branch NAT with non-default segment

    Features: CFD, BRANCH NAT, VRF, SNAT
    testbed: AraoAutoTestbed1
    suite: py3_VXOA_Test_System_9.0_NAT_CFD
    author: Daneswari

    1. Create two segments (blue and green) with zones (Default) in Orchestrator
    2. Create a deployment profile with three interfaces (two WAN and one LAN) and assign the segment blue to lan interface
    3. Enable subnet sharing on both the appliances
    4. Create a BIO and apply BIO
    5. Configure a NAT rule on the appliance. Source IP - tga datapath IP
    6. Send traffic from tga to tgb datapath IP
    7. Verify the NAT flow details in the Orchestrator
    8. Verify the tunbug nf9 output to check lan0 in NAT rule

    """

    def init(self):
        self.src_segment = "blue"
        self.dst_segment = "blue"
        self.zones = ["Default"]

    def test_cfd_vxoa_branch_nat_vrf_te1484_VXOA83495(self):
        self.add_segments([self.src_segment])
        self.enableSubnetSharing_vrf(self.sps)
        self.MPLS1 = self.get_label_ids(labels=[self.drive_data['all_wan_labels'][0]])[0]
        self.INET1 = self.get_label_ids(labels=[self.drive_data['all_wan_labels'][2]])[0]
        self.update_deployment_profile_vrf(self.sp1,interfaces=[self.dep_interfaces[2]], vrfs=[self.src_segment], zones=self.zones, only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sp1,interfaces=self.dep_interfaces[:2], label_update=True, labels=self.drive_data['all_wan_labels'][:4:2])
        self.update_deployment_profile_vrf(self.sp2,interfaces=[self.dep_interfaces[2]], vrfs=[self.dst_segment], zones=self.zones, only_vrf_update=True)
        self.update_deployment_profile_vrf(self.sp2,interfaces=self.dep_interfaces[:2], label_update=True, labels=self.drive_data['all_wan_labels'][:4:2])
        self.removeBIO()
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": [self.MPLS1, self.INET1], "backup": []},
                     'boostTraffic': True,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"], "localBreakout": {"primary": [self.INET1], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.Catchall, sps=[self.sp1, self.sp2])

        self.step.genStep("Create a NAT Pool in the NAT tab")
        self.create_nat_pool(sp=self.sp1, direction="outbound", name="Test", subnet=self.pool_ip+"/32", comment="Automation")
        self.step.genStep("Configure a NAT rule on the appliance. Source IP - tga datapath IP")
        nat_ip = ".".join(self.flow_dst_ip.split(".")[:-1])+".30"
        self.create_nat_rule(sp=self.sp1, intf=self.dep_interfaces[2], src_subnet=self.flow_dst_ip+"/32",trans_src=nat_ip+"/32", direction="outbound", comment="Automation")
        self.step.genStep("Verify the tunbug nf9 output to check lan0 in NAT rule")
        try:
            out = self.spsessions[0].execute("tunbug nf9")
            self.step.genStep("tunbug nf9 output: {}".format(out))
            assert_true(self.dep_interfaces[2] in out)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

        self.sendallTraffic(src=self.traffic_src, dst=self.traffic_dst, ping=True, tcp_ports=[], udp_ports=[])
        self.step.genStep("Verify the NAT flow details in the Orchestrator")

        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"

        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"

        expected_flow_seg_details_sp1 = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': src_seg
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': dst_seg
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Source Zone',
             'value': src_zone
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Dest Zone',
             'value': dst_zone
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'NAT',
             'sub_section': 'LAN SNAT',
             'flow_field': 'NAT type',
             'value': 'source-nat'
             },
            {'section': 'NAT',
             'sub_section': 'LAN SNAT',
             'flow_field': 'NAT direction',
             'value': 'outbound'
             },
            {'section': 'NAT',
             'sub_section': 'LAN SNAT',
             'flow_field': 'NAT IP',
             'value': nat_ip
             },
            {'section': 'NAT',
             'sub_section': 'LAN SNAT',
             'flow_field': 'Original IP',
             'value': self.flow_dst_ip
             }]

        expected_flow_seg_details_sp2 = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Source Zone',
             'value': src_zone
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Dest Zone',
             'value': dst_zone
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             }]
        assert_true(self.verifyFlowDetail(src_ip=nat_ip, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_seg_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=nat_ip, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_seg_details_sp2))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.removeBIO()
            self.step.genStep("Delete NAT rule on the appliance")
            self.delete_nat_rule(sp=self.sp1)
            self.step.genStep("Delete NAT Pool in the NAT tab")
            self.delete_nat_pool(sp=self.sp1)
            for wanem_sess in self.all_wanem_sess:
                wanem_sess.close()
            self.abortTraffic()
            self.resetFlows()
            self.delete_segments()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)