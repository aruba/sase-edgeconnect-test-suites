import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf_selfgen_selfdest,
    pytest.mark.test_tc28_selfgen_sub_int_to_wan_tg_blue_vrf_def_zone_to_def_vrf_def_zone_admin_down,
    pytest.mark.skip()
]
class TestTc28SelfgenSubIntToWanTgBlueVrfDefZoneToDefVrfDefZoneAdminDown(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-60613: Testcase for Selfgen traffic from Sub interface to wan side TG over overlay
                with Blue segment and Default zone on lan side to Default segment Default zone on wan side with admin down scenario
                Features: CFD, VRF, ZBF, Selfgen, Selfdest, Firewall, Security policy, VLAN, Interface
    author: Anil Rao
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface1] #lan0
        self.interfaces_sp2 = [self.apply_vrf_interface1] #lan0
        self.zones = ["Default"]
        self.vrfs_sp1 = [self.blue_segment]
        self.vrfs_sp2 = ["Default"]
        self.src_segment = self.vrfs_sp1[0]
        self.dst_segment = self.vrfs_sp2[0]
        self.lan0_subint_mask = 29
        self.vlan_300 = "300"
        self.update_dep_lan0_300_no_VLAN = [
            {
                "vrf": self.vrfs_sp1[0],
                "zone": self.zones[0],
                "label": self.all_lan_labels[1],
                "ip": self.lan0_sub_int_ip2  #ECVA lan0.300 sub ifcae ip
            }]
        self.update_dep_lan0_300 = [
            {
                "vrf": self.vrfs_sp1[0],
                "zone": self.zones[0],
                "label": self.all_lan_labels[1],
                "ip": self.lan0_sub_int_ip2,  #ECVA lan0.300 sub ifcae ip
                "vlan": self.vlan_300
            }]

    def test_tc28_selfgen_sub_int_to_wan_tg_blue_vrf_def_zone_to_def_vrf_def_zone_admin_down(self):
        self.step.genStep("Update deployment profile of ECVA with lan0 interface in Default segment and Default zone")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_sp1,
                                           vrfs=self.vrfs_sp2, zones=[self.zones[0]])
        self.step.genStep("Update deployment profile of ECVB with lan0 interface in Default segment and Default zone")
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces_sp2,
                                           vrfs=self.vrfs_sp2, zones=[self.zones[0]])
        self.step.genStep(
            "Update deployment profile of ECVA with lan0.300 interface in blue segment and Default zone")
        self.add_sub_interface(self.sp1, self.interfaces_sp1[0], self.lan0_sub_int_ip2, vlan=self.vlan_300, mask=self.lan0_subint_mask,
                               update_dep=self.update_dep_lan0_300[0])

        self.step.genStep("Enable subnet sharing between appliances")
        self.enableSubnetSharing_vrf(self.sps)
        self.step.genStep("Create BIO and apply it to appliances")
        self.createBIO_vrf()
        self.applyBIO(BIO=self.Catchall, sps=[self.sp1, self.sp2])
        self.step.genInfo("Waiting for BIO to be applied")
        time.sleep(60)
        self.step.genStep("Add DNAT rule")
        self.addIntersegment_DNAT(src_segment=self.vrfs_sp1[0], dst_segment=self.vrfs_sp2[0], dst_ip=self.dnat_dest_ip1)
        self.step.genStep("Add Security Policy")
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_sp1[0],
                                   dst_segment=self.vrfs_sp2[0], action="allow")

        self.step.genStep("Now admin down lan0.300 interface and check ping fails")
        self.interfaceConfig(self.sp1, self.interfaces_sp1[0]+"."+self.vlan_300, state=False)

        self.step.genStep("Ping to tgb eth1 with -seg option as blue and -I as lan0.300 IP")
        self.sendallTraffic(src=self.sp1, dst=self.sp2, src_ip=self.lan0_sub_int_flow_ip2, ping=False, ping_sp=True,
            src_type='sp', dst_type='sp', dst_ip=self.flow_dst_ip2, seg=self.vrfs_sp1[0], ping_int=self.lan0_sub_int_flow_ip2)

        self.step.genStep("Verify 0 flow count in ECVA, as the lan0.300 interface is admin down")
        assert_true(self.verifyFlowsCount(0, ports=['0'], protocol="icmp", sp=self.sp1, src_ip=self.lan0_sub_int_flow_ip2,
                                          dst_ip=self.flow_dst_ip2))
        self.abortSpTraffic(src=self.sp1, only_source=True)
        self.resetFlows()

        self.step.genStep("Now admin up lan0.300 interface and check ping works")
        self.interfaceConfig(self.sp1, self.interfaces_sp1[0]+"."+self.vlan_300, state=True)
        self.step.genStep("Ping to tgb eth1 with -seg option as blue and -I as lan0.300 IP")
        self.sendallTraffic(src=self.sp1, dst=self.sp2, src_ip=self.lan0_sub_int_flow_ip2, ping=False, ping_sp=True,
            src_type='sp', dst_type='sp', dst_ip=self.flow_dst_ip2, seg=self.vrfs_sp1[0], ping_int=self.lan0_sub_int_flow_ip2)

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
             'flow_field': 'Reason',
             'value': 'Allowed by peer'
             }]

        assert_true(self.verifyFlowDetail(src_ip=self.lan0_sub_int_flow_ip2, dst_ip=self.flow_dst_ip2, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_seg_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.lan0_sub_int_flow_ip2, dst_ip=self.flow_dst_ip2, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_seg_details_sp2))

        self.abortSpTraffic(src=self.sp1, only_source=True)
        self.resetFlows()

        self.step.genStep("Now check the same scenario without VLAN and lan0 and lan0.300 interface in blue segment")
        self.del_sub_interface(self.sp1, self.interfaces_sp1[0], self.lan0_sub_int_ip2, vlan=self.vlan_300)
        self.step.genStep("Update deployment profile of ECVA with lan0 interface in Blue segment and Default zone")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_sp1,
                                           vrfs=self.vrfs_sp1, zones=[self.zones[0]])

        self.step.genStep("Update deployment profile of ECVA with lan0.300 interface in Blue segment and Default zone")
        self.add_sub_interface(self.sp1, self.interfaces_sp1[0], self.lan0_sub_int_ip2, mask=self.lan0_subint_mask,
                               update_dep=self.update_dep_lan0_300_no_VLAN[0])

        self.step.genStep("Now admin down lan0 interface and check ping fails")
        self.interfaceConfig(self.sp1, self.interfaces_sp1[0], state=False)
        self.step.genStep("Ping to tgb eth1 with -seg option as blue and -I as lan0.300 IP")
        self.sendallTraffic(src=self.sp1, dst=self.sp2, src_ip=self.lan0_sub_int_flow_ip2, ping=False, ping_sp=True,
            src_type='sp', dst_type='sp', dst_ip=self.flow_dst_ip2, seg=self.vrfs_sp1[0], ping_int=self.lan0_sub_int_flow_ip2)

        self.step.genStep("Verify 0 flow count in ECVA, as the lan0 interface is admin down")
        assert_true(self.verifyFlowsCount(0, ports=['0'], protocol="icmp", sp=self.sp1, src_ip=self.lan0_sub_int_flow_ip2,
                                          dst_ip=self.flow_dst_ip2))
        self.abortSpTraffic(src=self.sp1, only_source=True)
        self.resetFlows()

        self.step.genStep("Now admin up lan0 interface and check ping works")
        self.interfaceConfig(self.sp1, self.interfaces_sp1[0], state=True)

        self.step.genStep("Ping to tgb eth1 with -seg option as blue and -I as lan0.300 IP")
        self.sendallTraffic(src=self.sp1, dst=self.sp2, src_ip=self.lan0_sub_int_flow_ip2, ping=False, ping_sp=True,
            src_type='sp', dst_type='sp', dst_ip=self.flow_dst_ip2, seg=self.vrfs_sp1[0], ping_int=self.lan0_sub_int_flow_ip2)

        assert_true(self.verifyFlowDetail(src_ip=self.lan0_sub_int_flow_ip2, dst_ip=self.flow_dst_ip2, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_seg_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.lan0_sub_int_flow_ip2, dst_ip=self.flow_dst_ip2, sp=self.sp2, port=0,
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
            self.del_sub_interface(self.sp1, self.interfaces_sp1[0], self.lan0_sub_int_ip2)
            self.step.genStep("Update deployment profile of ECVA with lan0 interface in Default segment and Default zone")
            self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_sp1,
                                       vrfs=self.vrfs_sp2, zones=[self.zones[0]])
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)