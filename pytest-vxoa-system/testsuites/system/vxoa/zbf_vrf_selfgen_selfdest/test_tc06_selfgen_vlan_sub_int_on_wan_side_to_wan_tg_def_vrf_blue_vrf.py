import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf_selfgen_selfdest,
    pytest.mark.test_tc06_selfgen_vlan_sub_int_on_wan_side_to_wan_tg_def_vrf_blue_vrf
]
class TestTc06SelfgenVlanSubIntOnWanSideToWanTgDefVrfBlueVrf(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-58434: Testcase for Selfgen traffic from wan side Sub interface on ECVA to wan side TG on ECVB
                1. with Default segment and Default zone on lan side
                2. with Blue segment and Default zone on lan side
                Features: VRF, ZBF, Selfgen, Selfdest, Firewall, Security policy
    author: Anil Rao
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface1, self.apply_vrf_interface2] #lan0, wan0
        self.interfaces_sp2 = [self.apply_vrf_interface1] #lan0
        self.zones = ["Default"]
        self.vrfs_sp1 = [self.blue_segment, "Default"]
        self.vrfs_sp2 = ["Default"]
        self.src_segment = self.vrfs_sp1[1]
        self.dst_segment = self.vrfs_sp1[1]
        self.vlan_100 = "100"
        self.wanem_eth1_intf_name = self.drive_data["apply_vrf_interface"][3]
        self.wanem_eth1_ip_mask = "24"
        self.wan0_sub_int_nw = self.drive_data["wan0_sub_int_nw"][0]
        self.update_dep_wan0_100 = [
            {
                "vrf": self.vrfs_sp1[1],
                "zone": self.zones[0],
                "label": self.all_wan_labels[0],
                "ip": self.wan0_sub_int_ip,  #ECVA wan0.100 sub ifcae ip - <redacted-ip>/24
                "vlan": self.vlan_100
            }]

    def test_tc06_selfgen_vlan_sub_int_on_wan_side_to_wan_tg_def_vrf_blue_vrf(self):
        self.step.genStep("Update deployment profile of ECVA with lan0 interface in Default segment and Default zone")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.interfaces_sp1[0]],
                                           vrfs=[self.vrfs_sp1[1]], zones=[self.zones[0]])
        self.step.genStep("Update deployment profile of ECVB with lan0 interface in Default segment and Default zone")
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=[self.interfaces_sp1[0]],
                                           vrfs=[self.vrfs_sp1[1]], zones=[self.zones[0]])
        self.step.genStep("Update deployment profile of ECVA with wan0 interface in label MPLS2")
        self.update_deployment_profile_vrf(self.sp1, label_update=True, interfaces=[self.interfaces_sp1[1]],
                                           vrfs=[self.vrfs_sp1[1]], zones=[self.zones[0]], labels=[self.wan0_sub_int_label])

        self.step.genStep(
            "Update deployment profile of ECVA with wan0.100 interface in Default segment and Default zone")
        self.add_sub_interface(self.sp1, self.interfaces_sp1[1], self.wan0_sub_int_ip, vlan=self.vlan_100, wanNexthop=self.wan0_sub_int_gw,
                               update_dep=self.update_dep_wan0_100[0])

        self.step.genStep("Create wanem eth1.100 IP address")
        try:
            wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
            for wanem in wanems:
                if self.traffic_dst7 in wanem['name']:
                    self.traffic_sess = session.Wan_Emulator(wanem)
            self.traffic_sess.execute("vconfig add {} {}".format(self.wanem_eth1_intf_name, self.vlan_100))
            self.traffic_sess.execute(
                "ip address add {1}/{2} dev {0}.{3}".format(self.wanem_eth1_intf_name, self.wan0_sub_int_gw,
                                                            self.wanem_eth1_ip_mask, self.vlan_100))
            self.traffic_sess.execute("service network restart")
            self.step.genInfo("Waiting for command to get completed")
            time.sleep(30)
            self.traffic_sess.execute(
                "route add -net {1}/{2} gw {3} dev {0}.{4}".format(self.wanem_eth1_intf_name, self.wan0_sub_int_nw,
                                            self.wanem_eth1_ip_mask, self.wan0_sub_int_ip, self.vlan_100))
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

        self.step.genStep("Ping to tgb from ECVA lan0 IP")
        self.sendallTraffic(src=self.sp1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, ping_sp=True,
                            src_type='sp', ping_int=self.flow_src_ip1)

        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"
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
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details_sp2))
        self.abortSpTraffic(src=self.sp1, only_source=True)
        self.resetFlows()

        self.step.genStep("Ping to tgb from ECVA wan0.100 IP")
        self.sendallTraffic(src=self.sp1, dst=self.traffic_dst1, src_ip=self.wan0_sub_int_ip, ping=False, ping_sp=True,
                            src_type='sp', ping_int=self.wan0_sub_int_ip)
        assert_true(self.verifyFlowDetail(src_ip=self.wan0_sub_int_ip, dst_ip=self.flow_dst_ip2, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.wan0_sub_int_ip, dst_ip=self.flow_dst_ip2, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details_sp2))
        self.abortSpTraffic(src=self.sp1, only_source=True)
        self.resetFlows()

        self.step.genStep("Update deployment profile of ECVA with lan0 interface in Blue segment and Default zone")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.interfaces_sp1[0]],
                                           vrfs=[self.vrfs_sp1[0]], zones=[self.zones[0]])
        self.step.genStep("Add DNAT rule")
        self.addIntersegment_DNAT(src_segment=self.vrfs_sp1[0], dst_segment=self.vrfs_sp2[0], dst_ip=self.dnat_dest_ip1)
        self.step.genStep("Add Security Policy")
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_sp1[0],
                                   dst_segment=self.vrfs_sp2[0], action="allow")
        self.step.genStep("Ping to tgb eth1 with -seg option as blue and -I as lan0 IP")
        self.sendallTraffic(src=self.sp1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, ping_sp=True,
                            src_type='sp', seg=self.vrfs_sp1[0], ping_int=self.flow_src_ip1)

        self.src_segment = self.vrfs_sp1[0]
        self.dst_segment = self.vrfs_sp2[0]
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"
        map_name = self.zones[0] + " to " + self.zones[0] + " (" + str(src_zone_id) + "_" + str(dst_zone_id) + ")"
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
            self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_sp1[0],
                                       dst_segment=self.vrfs_sp2[0], action="deny")
            self.deleteIntersegment_DNAT(segment=self.vrfs_sp1[0])
            self.gmsrest.removeApplyOverlay()
            self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.interfaces_sp1[0]],
                                               vrfs=[self.vrfs_sp1[1]], zones=[self.zones[0]])
            self.del_sub_interface(self.sp1, self.interfaces_sp1[1], self.wan0_sub_int_ip, vlan=self.vlan_100)
            self.update_deployment_profile_vrf(self.sp1, label_update=True, interfaces=[self.interfaces_sp1[1]],
                                               vrfs=[self.vrfs_sp1[1]], zones=[self.zones[0]],
                                               labels=[self.all_wan_labels[0]])
            self.step.genStep("Remove routes and eth1.100 interface from wanem")
            try:
                wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
                for wanem in wanems:
                    if self.traffic_dst7 in wanem['name']:
                        self.traffic_sess = session.Wan_Emulator(wanem)
                self.traffic_sess.execute("route del -net {}/{}".format(self.wan0_sub_int_nw, self.wanem_eth1_ip_mask))
                self.traffic_sess.execute("vconfig rem {}.{}".format(self.wanem_eth1_intf_name, self.vlan_100))
                self.traffic_sess.execute("service network restart")
                self.step.genInfo("Waiting for command to get completed")
                time.sleep(30)
            except Exception as e:
                self.step.genStep("Exception: {}".format(e))
            finally:
                self.traffic_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)