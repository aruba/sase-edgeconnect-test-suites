import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf_selfgen_selfdest,
    pytest.mark.test_tc18_subint_with_blue_vrf_to_subint_with_red_vrf_from_tga_to_tgb
]
class TestTc18SubintWithBlueVrfToSubintWithRedVrfFromTgaToTgb(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-58444: Testcase for traffic from tga to tgb via sub interfaces on ECVA and ECVB
                1. with red segment on lan0 sub-interface at ECVA and blue segment on lan0 sub-interface at ECVB
            Features: VRF, ZBF, Selfgen, Selfdest, Firewall, Security policy, VLAN, Sub-interface
    author: Anil Rao
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface1]  # lan0
        self.interfaces_sp2 = [self.apply_vrf_interface1]  # lan0
        self.zones = ["Default"]
        self.vrf_default = ["Default"]
        self.vrfs_1 = [self.red_segment]
        self.vrfs_2 = [self.blue_segment]
        self.src_segment = self.vrfs_1[0]
        self.dst_segment = self.vrfs_2[0]
        self.vlan_100 = "100"
        self.vlan_200 = "200"
        self.lan0_sub_int_ip1_sp1 = self.drive_data["lan0_sub_int_ip"][2]
        self.lan0_sub_int_ip1_sp2 = self.drive_data["lan0_sub_int_ip"][4]
        self.tga_eth1_100_ip = self.drive_data["lan0_sub_int_ip"][3]
        self.tgb_eth1_200_ip = self.drive_data["lan0_sub_int_ip"][5]
        self.lan0_sub_int_nw_sp1 = self.drive_data["lan0_sub_int_nw"][0]
        self.lan0_sub_int_nw_sp2 = self.drive_data["lan0_sub_int_nw"][1]
        self.tga_eth1_intf_name = self.drive_data["apply_vrf_interface"][3]
        self.tga_eth1_ip_mask = "24"
        self.update_dep_lan0_100 = [
            {
                "vrf": self.vrfs_1[0],
                "zone": self.zones[0],
                "label": self.all_lan_labels[1],
                "ip": self.lan0_sub_int_ip1_sp1,  # ECVA lan0.100 sub ifcae ip - <redacted-ip>/24
                "vlan": self.vlan_100
            }]
        self.update_dep_lan0_200 = [
            {
                "vrf": self.vrfs_2[0],
                "zone": self.zones[0],
                "label": self.all_lan_labels[1],
                "ip": self.lan0_sub_int_ip1_sp2,  # ECVA lan0.100 sub ifcae ip - <redacted-ip>/24
                "vlan": self.vlan_200
            }]

    def test_tc18_subint_with_blue_vrf_to_subint_with_red_vrf_from_tga_to_tgb(self):
        self.step.genStep("Update deployment profile of ECVA with lan0 interface in default segment and default zone")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_sp1, vrfs=self.vrf_default, zones=[self.zones[0]])
        self.step.genStep(
            "Update deployment profile of ECVA with lan0.100 interface in Red segment and Default zone")
        self.add_sub_interface(self.sp1, self.interfaces_sp1[0], self.lan0_sub_int_ip1_sp1, vlan=self.vlan_100,
                               update_dep=self.update_dep_lan0_100[0])

        self.step.genStep("Create tga eth1.100 IP address")
        try:
            tgs = createSpecificTgInfos([self.traffic_src1], 'full')
            self.traffic_sess = tgs[0]['tgsess']
            self.traffic_sess.execute("vconfig add {} {}".format(self.tga_eth1_intf_name, self.vlan_100))
            self.traffic_sess.execute(
                "ip address add {1}/{2} dev {0}.{3}".format(self.tga_eth1_intf_name, self.tga_eth1_100_ip,
                                                            self.tga_eth1_ip_mask, self.vlan_100))
            self.traffic_sess.execute("service network restart")
            self.step.genInfo("Waiting for command to get completed")
            time.sleep(30)
            self.step.genStep("Add route in tga, to reach tgb eth1.200 IP, via eth1.100 of tga")
            self.traffic_sess.execute(
                "route add -net {1}/{2} gw {3} dev {0}.{4}".format(self.tga_eth1_intf_name, self.lan0_sub_int_nw_sp2,
                                                                   self.tga_eth1_ip_mask, self.lan0_sub_int_ip1_sp1,
                                                                   self.vlan_100))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        finally:
            self.traffic_sess.close()

        self.step.genStep("Update deployment profile of ECVB with lan0 interface in default segment and default zone")
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces_sp2,
                                           vrfs=self.vrf_default, zones=[self.zones[0]])
        self.step.genStep(
            "Update deployment profile of ECVB with lan0.200 interface in Blue segment and Default zone")
        self.add_sub_interface(self.sp2, self.interfaces_sp2[0], self.lan0_sub_int_ip1_sp2, vlan=self.vlan_200,
                               update_dep=self.update_dep_lan0_200[0])

        self.step.genStep("Create tgb eth1.200 IP address")
        try:
            tgs = createSpecificTgInfos([self.traffic_dst1], 'full')
            self.traffic_sess = tgs[0]['tgsess']
            self.traffic_sess.execute("vconfig add {} {}".format(self.tga_eth1_intf_name, self.vlan_200))
            self.traffic_sess.execute(
                "ip address add {1}/{2} dev {0}.{3}".format(self.tga_eth1_intf_name, self.tgb_eth1_200_ip,
                                                            self.tga_eth1_ip_mask, self.vlan_200))
            self.traffic_sess.execute("service network restart")
            self.step.genInfo("Waiting for command to get completed")
            time.sleep(30)
            self.traffic_sess.execute(
                "route add -net {1}/{2} gw {3} dev {0}.{4}".format(self.tga_eth1_intf_name, self.lan0_sub_int_nw_sp1,
                                                                   self.tga_eth1_ip_mask, self.lan0_sub_int_ip1_sp2,
                                                                   self.vlan_200))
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
        self.addIntersegment_DNAT(src_segment=self.vrfs_1[0], dst_segment=self.vrfs_2[0], dst_ip=self.lan0_sub_int_nw_sp2 + '/' + self.tga_eth1_ip_mask)
        self.step.genStep("Add Security Policy")
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_1[0],
                                   dst_segment=self.vrfs_2[0], action="allow")

        self.step.genStep("Verify traffic with ping <tgb> when lan0.100 interface is in red segment")
        self.sendallTraffic(src=self.traffic_src1, dst_type='', dst_ip=self.tgb_eth1_200_ip, ping=True, tcp_ports=[],
                            udp_ports=[])

        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"
        map_name = self.zones[0] + " to " + self.zones[0] + " (" + str(src_zone_id) + "_" + str(dst_zone_id) + ")"

        if self.beyond9600:
            natted_ip = {'section': 'General',
                         'sub_section': 'Segments',
                         'flow_field': 'NATed Dest IP',
                         'value': "None"
                         }
        else:
            natted_ip = {'section': 'General',
                         'sub_section': 'Segments',
                         'flow_field': 'NATed Dest IP',
                         'value': self.tgb_eth1_200_ip
                         }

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
                natted_ip,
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
             'value': self.lan0_sub_int_ip1_sp2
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

        assert_true(self.verifyFlowDetail(src_ip=self.tga_eth1_100_ip, dst_ip=self.tgb_eth1_200_ip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.tga_eth1_100_ip, dst_ip=self.tgb_eth1_200_ip, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details_sp2))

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
            self.del_sub_interface(self.sp1, self.interfaces_sp1[0], self.lan0_sub_int_ip1_sp1, vlan=self.vlan_100)
            self.del_sub_interface(self.sp2, self.interfaces_sp2[0], self.lan0_sub_int_ip1_sp2, vlan=self.vlan_200)
            self.step.genStep("Delete DNAT rule")
            self.deleteIntersegment_DNAT(segment=self.vrfs_1[0])
            self.step.genStep("Delete Security Policy")
            self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_1[0],
                                       dst_segment=self.vrfs_2[0], action="deny")
            self.step.genStep("Remove routes and eth1.100 from tga and eth1.200 from tgb")
            try:
                tgs = createSpecificTgInfos([self.traffic_src1, self.traffic_dst1], 'full')
                self.traffic_src_sess = tgs[0]['tgsess']
                self.traffic_dst_sess = tgs[1]['tgsess']
                self.traffic_src_sess.execute("route del -net {}/{}".format(self.lan0_sub_int_nw_sp2, self.tga_eth1_ip_mask))
                self.traffic_dst_sess.execute("route del -net {}/{}".format(self.lan0_sub_int_nw_sp1, self.tga_eth1_ip_mask))
                self.traffic_src_sess.execute("vconfig rem {}.{}".format(self.tga_eth1_intf_name, self.vlan_100))
                self.traffic_dst_sess.execute("vconfig rem {}.{}".format(self.tga_eth1_intf_name, self.vlan_200))
                self.traffic_src_sess.execute("service network restart")
                self.traffic_dst_sess.execute("service network restart")
                self.step.genInfo("Waiting for command to get completed")
                time.sleep(30)
            except Exception as e:
                self.step.genStep("Exception: {}".format(e))
            finally:
                self.traffic_src_sess.close()
                self.traffic_dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)