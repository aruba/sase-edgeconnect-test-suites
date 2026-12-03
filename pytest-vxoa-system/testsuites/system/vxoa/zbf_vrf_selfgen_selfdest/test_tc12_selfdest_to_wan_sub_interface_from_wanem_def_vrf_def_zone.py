import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf_selfgen_selfdest,
    pytest.mark.test_tc12_selfdest_to_wan_sub_interface_from_wanem_def_vrf_def_zone
]
class TestTc12SelfdestToWanSubInterfaceFromWanemDefVrfDefZone(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-58429: Testcase for Selfdest traffic from wanem to wan0.100
    author: Anil Rao
    Features: VRF, ZBF, Selfgen, Selfdest, Firewall, Security policy, VLAN, Sub-interface
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface2] #wan0
        self.zones = ["Default"]
        self.vrfs_sp1 = ["Default"]
        self.src_segment = self.vrfs_sp1[0]
        self.dst_segment = self.vrfs_sp1[0]
        self.vlan_100 = "100"
        self.wanem_eth1_intf_name = self.drive_data["apply_vrf_interface"][3]
        self.wanem_eth1_ip_mask = "24"
        self.wan0_sub_int_nw = self.drive_data["wan0_sub_int_nw"][0]
        self.update_dep_wan0_100 = [
            {
                "vrf": self.vrfs_sp1[0],
                "zone": self.zones[0],
                "label": self.all_wan_labels[0],
                "ip": self.wan0_sub_int_ip,  # ECVA wan0.100 sub ifcae ip - <redacted-ip>/24
                "vlan": self.vlan_100
            }]

    def test_tc12_selfdest_to_wan_sub_interface_from_wanem_def_vrf_def_zone(self):
        self.step.genStep(
            "Update deployment profile of ECVA with wan0.100 interface in Default segment and Default zone")
        self.add_sub_interface(self.sp1, self.interfaces_sp1[0], self.wan0_sub_int_ip, vlan=self.vlan_100,
                               wanNexthop=self.wan0_sub_int_gw, update_dep=self.update_dep_wan0_100[0])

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
                                                                   self.wanem_eth1_ip_mask, self.wan0_sub_int_ip,
                                                                   self.vlan_100))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        finally:
            self.traffic_sess.close()

        self.step.genStep("Verify Selfdest traffic with ping to <wan0.100_IP> from wanem")
        self.sendallTraffic(src=self.traffic_dst7, src_type='wanem', dst_type='', dst_ip=self.wan0_sub_int_ip, wanem_ip=self.wan0_sub_int_gw)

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

        assert_true(self.verifyFlowDetail(src_ip=self.wan0_sub_int_gw, dst_ip=self.wan0_sub_int_ip, sp=self.sp1, port=0,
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
            self.del_sub_interface(self.sp1, self.interfaces_sp1[0], self.wan0_sub_int_ip, vlan=self.vlan_100)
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