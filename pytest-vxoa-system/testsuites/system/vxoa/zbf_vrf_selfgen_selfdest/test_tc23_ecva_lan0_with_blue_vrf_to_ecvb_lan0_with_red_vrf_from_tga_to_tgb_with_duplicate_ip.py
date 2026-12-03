import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf_selfgen_selfdest,
    pytest.mark.test_tc23_ecva_lan0_with_blue_vrf_to_ecvb_lan0_with_red_vrf_from_tga_to_tgb_with_duplicate_ip
]
class TestTc23EcvaLan0WithBlueVrfToEcvbLan0WithRedVrfFromTgaToTgbWithDuplicateIp(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-60615: Testcase for traffic from tga to tgb with duplicate IP for tgs connected to lan interfaces on ECVA and ECVB
                1. with blue segment on lan0 interface at ECVA and Red segment on lan0 interface at ECVB
    author: Anil Rao
    """

    def init(self):
        self.interfaces_lan0_sp1 = [self.apply_vrf_interface1]  # lan0
        self.interfaces_lan0_sp2 = [self.apply_vrf_interface1]  # lan0
        self.zones = ["Default"]
        self.vrf_default = ["Default"]
        self.vrfs_1 = [self.blue_segment]
        self.vrfs_2 = [self.red_segment]
        self.src_segment = self.vrfs_1[0]
        self.dst_segment = self.vrfs_2[0]
        self.lan0_ip1_sp1 = self.flow_src_ip1
        self.lan0_ip1_sp2 = self.snat_ip[0]
        self.tga_eth1_intf_name = self.drive_data["apply_vrf_interface"][3]
        self.tga_eth1_ip_mask = "24"
        self.virtual_ip = (lab_credentials.get('ip_0120'))
        self.virtual_ip_mask = "32"

    def test_tc23_ecva_lan0_with_blue_vrf_to_ecvb_lan0_with_red_vrf_from_tga_to_tgb_with_duplicate_ip(self):
        self.step.genStep("Update deployment profile of ECVA with lan0 interface in blue segment and default zone")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_lan0_sp1, vrfs=self.vrfs_1, zones=[self.zones[0]])

        self.step.genStep("Get tga eth1 IP address")
        try:
            tgs = createSpecificTgInfos([self.traffic_src1], 'full')
            self.traffic_sess = tgs[0]['tgsess']
            self.tga_eth1_ip = tgs[0]['datapath_ip']
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        finally:
            self.traffic_sess.close()

        self.step.genStep("Update deployment profile of ECVB with lan0 interface in red segment and default zone, with IP address same as ECVA lan0")
        self.update_deployment_profile_vrf(self.sp2, all_update=False, ip_update=True, interfaces=self.interfaces_lan0_sp2,
                                        vrfs=self.vrfs_2, zones=[self.zones[0]], ips=[self.lan0_ip1_sp1], zone_update=True)

        self.step.genStep("Change tgb eth1 IP address to tga eth1 IP address")
        try:
            tgs = createSpecificTgInfos([self.traffic_dst1], 'full')
            self.traffic_sess = tgs[0]['tgsess']
            self.tgb_eth1_ip = tgs[0]['datapath_ip']
            self.traffic_sess.execute(
                "ifconfig {} {}/{}".format(self.tga_eth1_intf_name, self.tga_eth1_ip, self.tga_eth1_ip_mask))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        finally:
            self.traffic_sess.close()

        self.step.genStep("Enable subnet sharing between appliances")
        self.enableSubnetSharing_vrf(self.sps)
        self.step.genStep("Create BIO and apply it to appliances")
        self.createBIO_vrf()
        self.applyBIO(BIO=self.Catchall, sps=[self.sp1, self.sp2])
        self.step.genInfo("Waiting for BIO to be applied")
        time.sleep(60)

        self.step.genStep("Add DNAT rule")
        self.addIntersegment_DNAT(src_segment=self.vrfs_1[0], dst_segment=self.vrfs_2[0],
                        dst_ip=self.virtual_ip + '/' + self.virtual_ip_mask, trans_dst_ip=self.tga_eth1_ip + '/' + self.virtual_ip_mask)
        self.step.genStep("Add Security Policy")
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_1[0],
                                   dst_segment=self.vrfs_2[0], action="allow")

        self.step.genStep("Verify traffic with ping <tgb>")
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.tga_eth1_ip, dst_ip=self.virtual_ip, ping=True, tcp_ports=[], udp_ports=[])

        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"
        map_name = self.zones[0] + " to " + self.zones[0] + " (" + str(src_zone_id) + "_" + str(dst_zone_id) + ")"
        expected_segment_flow_details_sp1 = [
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
             'sub_section': 'Segments',
             'flow_field': 'NATed Dest IP',
             'value': self.virtual_ip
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

        expected_segment_flow_details_sp2 = [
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
             'value': 'None'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'NATed Source IP',
             'value': self.lan0_ip1_sp1
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Reason',
             'value': 'Allowed by peer'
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

        assert_true(self.verifyFlowDetail(src_ip=self.tga_eth1_ip, dst_ip=self.tga_eth1_ip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.tga_eth1_ip, dst_ip=self.tga_eth1_ip, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details_sp2))

        self.step.genStep("Verify return traffic with ping")
        self.validate_ping_traffic()

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic(only_source=True)
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            self.gmsrest.removeApplyOverlay()
            self.step.genStep("Delete DNAT rule")
            self.deleteIntersegment_DNAT(segment=self.vrfs_1[0])
            self.step.genStep("Delete Security Policy")
            self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_1[0],
                                       dst_segment=self.vrfs_2[0], action="deny")
            self.step.genStep("Revert back tga and tgb eth1 IP address")
            try:
                tgs = createSpecificTgInfos([self.traffic_dst1], 'full')
                self.traffic_dst_sess = tgs[0]['tgsess']
                self.traffic_dst_sess.execute("service network restart")
                self.step.genInfo("Waiting for command to get completed")
                time.sleep(30)
            except Exception as e:
                self.step.genStep("Exception: {}".format(e))
            finally:
                self.traffic_dst_sess.close()
            self.step.genStep("Revert deployment profile for ECVA lan0")
            self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_lan0_sp1,
                                               vrfs=self.vrf_default, zones=self.zones)
            self.step.genStep("Revert deployment profile for ECVB lan0")
            self.update_deployment_profile_vrf(self.sp2, all_update=False, ip_update=True,
                                               interfaces=self.interfaces_lan0_sp2, vrfs=self.vrf_default,
                                               zones=[self.zones[0]], ips=[self.lan0_ip1_sp2], zone_update=True)
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)