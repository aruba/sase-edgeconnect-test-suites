import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf_selfgen_selfdest,
    pytest.mark.test_tc02_selfgen_to_wanem_wan_tg_blue_vrf_blue_zone_to_def_vrf_def_zone
]
class TestTc02SelfgenToWanemWanTgBlueVrfBlueZoneToDefVrfDefZone(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-58425: Testcase for Selfgen traffic to wanem(passthrough) and wan side TG over overlay with
                Blue segment and Blue zone on lan side to Default segment Default zone on wan side scenario
    Features: VRF, ZBF, Selfgen, Selfdest, Firewall, Security policy
    author: Anil Rao
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface1] #lan0
        self.interfaces_sp2 = [self.apply_vrf_interface1] #lan0
        self.zones = [self.blue_zone, "Default"]
        self.vrfs_sp1 = [self.blue_segment]
        self.vrfs_sp2 = ["Default"]
        self.src_segment = self.vrfs_sp2[0]
        self.dst_segment = self.vrfs_sp2[0]

    def test_tc02_selfgen_to_wanem_wan_tg_blue_vrf_blue_zone_to_def_vrf_def_zone(self):
        self.step.genStep("Add {} zone to Orchestrator".format(self.zones[0]))
        self.add_zones([self.zones[0]])
        self.step.genStep("Update deployment profile of ECVA with lan0 interface in blue segment and blue zone")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_sp1,
                                           vrfs=self.vrfs_sp1, zones=[self.zones[0]])
        self.step.genStep("Update deployment profile of ECVB with lan0 interface in Default segment and Default zone")
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces_sp2,
                                           vrfs=self.vrfs_sp2, zones=[self.zones[1]])

        self.step.genStep("Verify Selfgen traffic with ping to <wanem_IP> from ECVA when lan0 interface is in blue segment")
        self.sendallTraffic(src=self.sp1, dst=self.traffic_dst7, src_ip=self.flow_src_ip2, ping=False, ping_sp=True,
                            src_type='sp', dst_type='wanem', wanem_ip=self.ecva_wanem_eth1)

        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"

        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[1])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[1])
        src_zone = self.zones[1] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[1] + " (" + str(dst_zone_id) + ")"

        expected_segment_flow_details = [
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
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Reason',
             'value': 'Implicit Policy'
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
             }]

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip2, dst_ip=self.ecva_wanem_eth1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details))
        self.abortSpTraffic(src=self.sp1, only_source=True)
        self.resetFlows()

        self.step.genStep("Enable subnet sharing between appliances")
        self.enableSubnetSharing_vrf(self.sps)
        self.step.genStep("Create BIO and apply it to appliances")
        self.createBIO_vrf()
        self.applyBIO(BIO=self.Catchall, sps=[self.sp1, self.sp2])
        self.step.genInfo("Waiting for BIO to be applied")
        time.sleep(60)

        self.step.genStep("Ping to tgb eth1 with -seg option as blue")
        self.sendallTraffic(src=self.sp1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, ping_sp=True,
                            src_type='sp', seg=self.vrfs_sp1[0], use_only_seg=True)

        self.step.genStep("Verify 0 flow count in ECVB, as there is no DNAT and security policy")
        assert_true(self.verifyFlowsCount(0, ports=['0'], protocol="icmp", sp=self.sp2, src_ip=self.flow_src_ip1,
                                          dst_ip=self.flow_dst_ip2))
        self.abortSpTraffic(src=self.sp1, only_source=True)
        self.resetFlows()

        self.step.genStep("Add DNAT rule")
        self.addIntersegment_DNAT(src_segment=self.vrfs_sp1[0], dst_segment=self.vrfs_sp2[0], dst_ip=self.dnat_dest_ip1)

        self.step.genStep("Ping to tgb eth1 with -seg option as blue")
        self.sendallTraffic(src=self.sp1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, ping_sp=True,
                            src_type='sp', seg=self.vrfs_sp1[0], use_only_seg=True)

        self.step.genStep("Verify flow details in ECVA")
        self.src_segment = self.vrfs_sp1[0]
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[1])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[1] + " (" + str(dst_zone_id) + ")"
        map_name = self.zones[0] + " to " + self.zones[1] + " (" + str(src_zone_id) + "_" + str(dst_zone_id) + ")"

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
             'sub_section': 'Segments',
             'flow_field': 'DNAT Rule ID',
             'value': self.dnat_rule_id[0]
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Deny'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Reason',
             'value': 'Implicit Policy'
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
             }]

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_seg_details_sp1))
        self.abortSpTraffic(src=self.sp1, only_source=True)
        self.resetFlows()

        self.step.genStep("Add Security Policy")
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[1], src_segment=self.vrfs_sp1[0],
                                   dst_segment=self.vrfs_sp2[0], action="allow")

        self.step.genStep("Ping to tgb eth1 with -seg option as blue")
        self.sendallTraffic(src=self.sp1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, ping_sp=True,
                            src_type='sp', seg=self.vrfs_sp1[0], use_only_seg=True)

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
             'sub_section': 'Segments',
             'flow_field': 'DNAT Rule ID',
             'value': self.dnat_rule_id[0]
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Reason',
             'value': 'Policy'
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
             'flow_field': 'Map Name',
             'value': map_name
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Priority in Map',
             'value': self.dnat_rule_id[0]
             }]

        expected_flow_seg_details_sp2 = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'NATed Source IP',
             'value': self.snat_ip[0]
             },
            {'section': 'NAT',
             'sub_section': 'LAN SNAT',
             'flow_field': 'NAT IP',
             'value': self.snat_ip[0]
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Reason',
             'value': 'Allowed by peer'
             }]

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_seg_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_seg_details_sp2))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortSpTraffic(src=self.sp1, only_source=True)
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[1], src_segment=self.vrfs_sp1[0],
                                       dst_segment=self.vrfs_sp2[0], action="deny")
            self.deleteIntersegment_DNAT(segment=self.src_segment)
            self.gmsrest.removeApplyOverlay()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)