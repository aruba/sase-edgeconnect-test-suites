import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf_selfgen_selfdest,
    pytest.mark.test_tc14_selfdest_with_def_vrf_blue_vrf_from_tga_to_lan1_sub_int
]
class TestTc14SelfdestWithDefVrfBlueVrfFromTgaToLan1SubInt(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-58440: Testcase for Selfdest traffic from lan side TG to lan1 sub interface
                1. with Default segment on lan0 sub-interface and lan1 sub-interface
                2. with non-default segment on lan0 sub-interface and Default segment on lan1 sub-interface
                Features: VRF, ZBF, Selfgen, Selfdest, Firewall, Security policy, VLAN, Sub-interface
    author: Anil Rao
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface1, self.apply_vrf_interface3]  # lan0,lan1
        self.zones = ["Default", self.blue_zone]
        self.vrfs_1 = ["Default"]
        self.vrfs_2 = [self.blue_segment]
        self.vrfs_3 = [self.red_segment]
        self.src_segment = self.vrfs_1[0]
        self.dst_segment = self.vrfs_1[0]
        self.vlan_100 = "100"
        self.lan0_sub_int_ip1 = self.lan0_sub_int_ip3
        self.tga_eth1_100_ip = self.lan0_sub_int_ip4
        self.lan1_sub_int_ip1 = self.lan1_sub_int_ip1
        self.tga2_eth1_100_ip = self.lan1_sub_int_ip2
        self.tga_eth1_intf_name = self.drive_data["apply_vrf_interface"][3]
        self.lan0_sub_int_nw = self.drive_data["lan0_sub_int_nw"][0]
        self.lan1_sub_int_nw = self.drive_data["lan1_sub_int_nw"][0]
        self.tga_eth1_ip_mask = "24"
        self.update_dep_lan0_100 = [
            {
                "vrf": self.vrfs_1[0],
                "zone": self.zones[0],
                "label": self.all_lan_labels[1],
                "ip": self.lan0_sub_int_ip1,  # ECVA lan0.100 sub ifcae ip - <redacted-ip>/24
                "vlan": self.vlan_100
            }]
        self.update_dep_lan1_100 = [
            {
                "vrf": self.vrfs_1[0],
                "zone": self.zones[0],
                "label": self.all_lan_labels[1],
                "ip": self.lan1_sub_int_ip1,  # ECVA lan1.100 sub ifcae ip - <redacted-ip>/24
                "vlan": self.vlan_100
            }]

    def test_tc14_selfdest_with_def_vrf_blue_vrf_from_tga_to_lan1_sub_int(self):
        self.add_zones([self.zones[1]])
        self.step.genStep("Update deployment profile of ECVA with lan0 interface in default segment and default zone")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.interfaces_sp1[0]], vrfs=self.vrfs_1, zones=[self.zones[0]])
        self.step.genStep(
            "Update deployment profile of ECVA with lan0.100 interface in Default segment and Default zone")
        self.add_sub_interface(self.sp1, self.interfaces_sp1[0], self.lan0_sub_int_ip1, vlan=self.vlan_100,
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
            self.traffic_sess.execute(
                "route add -net {1}/{2} gw {3} dev {0}.{4}".format(self.tga_eth1_intf_name, self.lan1_sub_int_nw,
                                                                   self.tga_eth1_ip_mask, self.lan0_sub_int_ip1,
                                                                   self.vlan_100))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        finally:
            self.traffic_sess.close()

        self.step.genStep("Update deployment profile of ECVA with lan1 interface in default segment and default zone")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.interfaces_sp1[1]],
                                           vrfs=self.vrfs_1, zones=[self.zones[0]])
        self.step.genStep(
            "Update deployment profile of ECVA with lan1.100 interface in Default segment and Default zone")
        self.add_sub_interface(self.sp1, self.interfaces_sp1[1], self.lan1_sub_int_ip1, vlan=self.vlan_100,
                               update_dep=self.update_dep_lan1_100[0])

        self.step.genStep("Create tga2 eth1.100 IP address")
        try:
            tgs = createSpecificTgInfos([self.traffic_src2], 'full')
            self.traffic_sess = tgs[0]['tgsess']
            self.traffic_sess.execute("vconfig add {} {}".format(self.tga_eth1_intf_name, self.vlan_100))
            self.traffic_sess.execute(
                "ip address add {1}/{2} dev {0}.{3}".format(self.tga_eth1_intf_name, self.tga2_eth1_100_ip,
                                                            self.tga_eth1_ip_mask, self.vlan_100))
            self.traffic_sess.execute("service network restart")
            self.step.genInfo("Waiting for command to get completed")
            time.sleep(30)
            self.traffic_sess.execute(
                "route add -net {1}/{2} gw {3} dev {0}.{4}".format(self.tga_eth1_intf_name, self.lan1_sub_int_nw,
                                                                   self.tga_eth1_ip_mask, self.lan1_sub_int_ip1,
                                                                   self.vlan_100))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        finally:
            self.traffic_sess.close()

        self.step.genStep("Verify Selfdest traffic with ping <lan1.100_IP> -I <tga> when lan0.100 interface is in default segment")
        self.sendallTraffic(src=self.traffic_src1, dst_type='', dst_ip=self.lan1_sub_int_ip1, ping_int=self.tga_eth1_100_ip)

        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"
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

        assert_true(self.verifyFlowDetail(src_ip=self.tga_eth1_100_ip, dst_ip=self.lan1_sub_int_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details))
        self.abortTraffic(only_source=True)
        self.resetFlows()

        #self.step.genStep("Update lan0 interface vrf as blue")
        #self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.interfaces_sp1[0]],
        #                                  vrfs=self.vrfs_2, zones=[self.zones[1]])
        self.step.genStep(
            "Update deployment profile of ECVA with lan0.100 interface in Blue segment and Blue zone")
        self.update_dep_lan0_100 = [
            {"phy_interface": self.interfaces_sp1[0],
             "vrf": self.vrfs_2[0],
             "zone": self.zones[1],
             }]
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.interfaces_sp1[0]],
                                           vrfs=self.vrfs_2, zones=[self.zones[1]],
                                           sub_int_update=True, sub_interfaces=self.update_dep_lan0_100)
        self.step.genStep("Add DNAT rule")
        self.addIntersegment_DNAT(src_segment=self.vrfs_2[0], dst_segment=self.vrfs_1[0], dst_ip=self.lan1_sub_int_nw + '/' + self.tga_eth1_ip_mask)
        self.step.genStep("Add Security Policy")
        self.addSecurityPolicy_vrf(src_zone=self.zones[1], dst_zone=self.zones[0], src_segment=self.vrfs_2[0],
                                   dst_segment=self.vrfs_1[0], action="allow")

        self.step.genStep("Verify Selfdest traffic with ping <lan1.100_IP> -I <tga> when lan0.100 interface is in blue segment")
        self.sendallTraffic(src=self.traffic_src1, dst_type='', dst_ip=self.lan1_sub_int_ip1, ping_int=self.tga_eth1_100_ip)

        self.src_segment = self.vrfs_2[0]
        self.dst_segment = self.vrfs_1[0]
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[1])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[1] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"
        map_name = self.zones[1] + " to " + self.zones[0] + " (" + str(src_zone_id) + "_" + str(dst_zone_id) + ")"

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
                         'value': self.lan1_sub_int_ip1
                         }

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
        assert_true(self.verifyFlowDetail(src_ip=self.tga_eth1_100_ip, dst_ip=self.lan1_sub_int_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic(only_source=True)
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            self.del_sub_interface(self.sp1, self.interfaces_sp1[0], self.lan0_sub_int_ip1, vlan=self.vlan_100)
            self.del_sub_interface(self.sp1, self.interfaces_sp1[1], self.lan1_sub_int_ip1, vlan=self.vlan_100)
            self.step.genStep("Remove routes and eth1.100 interface from tga and tga2")
            try:
                tgs = createSpecificTgInfos([self.traffic_src1, self.traffic_src2], 'full')
                self.traffic_src_sess = tgs[0]['tgsess']
                self.traffic_dst_sess = tgs[1]['tgsess']
                self.traffic_src_sess.execute("route del -net {}/{}".format(self.lan1_sub_int_nw, self.tga_eth1_ip_mask))
                self.traffic_dst_sess.execute("route del -net {}/{}".format(self.lan1_sub_int_nw, self.tga_eth1_ip_mask))
                self.traffic_src_sess.execute("vconfig rem {}.{}".format(self.tga_eth1_intf_name, self.vlan_100))
                self.traffic_dst_sess.execute("vconfig rem {}.{}".format(self.tga_eth1_intf_name, self.vlan_100))
                self.traffic_src_sess.execute("service network restart")
                self.traffic_dst_sess.execute("service network restart")
                self.step.genInfo("Waiting for command to get completed")
                time.sleep(30)
            except Exception as e:
                self.step.genStep("Exception: {}".format(e))
            finally:
                self.traffic_src_sess.close()
                self.traffic_dst_sess.close()
            self.step.genStep("Delete DNAT rule")
            self.deleteIntersegment_DNAT(segment=self.vrfs_2[0])
            self.step.genStep("Delete Security Policy")
            self.addSecurityPolicy_vrf(src_zone=self.zones[1], dst_zone=self.zones[0], src_segment=self.vrfs_2[0],
                                       dst_segment=self.vrfs_1[0], action="deny")
            self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.interfaces_sp1[0]],
                                               vrfs=self.vrfs_1, zones=[self.zones[0]])
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)