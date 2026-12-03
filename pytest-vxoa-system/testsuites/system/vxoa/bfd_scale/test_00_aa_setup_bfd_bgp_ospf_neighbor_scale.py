import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ospf_vrf_temp import *
from api.cli.vspherecli import VsphereCli
import time


pytestmark = [
    pytest.mark.systemtest_vxoa_bfd_bgp_ospf_neighbor_scale,
    pytest.mark.test_00_aa_setup_bfd_bgp_ospf_neighbor_scale
]
class TestAaSetupBfdBgpOspfNeighborScale(SystemVxoaBfdBgpOspfNeighborScaleTemp, TestCase):
    """
    Setup testcase for BGP, OSPF neighbor scale to 64 peers with BFD.

    Test steps:
        1. Enable segmentation, add Red, Green, Yellow, Orange, Black segments
        2. Create sub-interfaces from lan0.10 to lan0.80 using the vlan id 10 to 80.
        3. Create labels.
        4. Enable subnet sharing on all the segments on ECVB.
        5. Update deployment.
        6. Create overlay and apply overlay.
        7. Assign 'default_rtmap_to_subsh' to all the segments on ECVB.
        8. Allow BGP and OSPF routes on 'default_rtmap_to_subsh' route map.
        9. Enable BFD globally on ECVB for all the segments
       10. Verify that BFD is enabled on ECVB for all the segments

    author: lab_user
    Category/group: Routing
    Feature: BGP, OSPF neighbor scale with BFD
    Supported version: <redacted-ip> and above
    """
    def init(self):
        self.BIO = self.drive_data["BIO"][0]
        self.segments = []
        self.labels_data = {"wan": {"1": {"name": "MPLS1", "active": True, "topology": 0}, "2": {"name": "INET1", "active": True, "topology": 0}, "3": {"name": "LTE", "active": True, "topology": 2},
                               "6": {"name": "INET2", "active": True, "topology": 0}, "7": {"name": "MPLS2", "active": True, "topology": 0}},
                            "lan": {"4": {"name": "Voice", "active": True, "topology": 0}, "5": {"name": "Data", "active": True, "topology": 0}}}
        self.vsphere_ip_addr = self.tb_params['VSPHERE-IPADRR']
        self.vsphere_username = self.tb_params['VSPHERE-USERNAME']
        self.vsphere_passwd = self.tb_params['VSPHERE-PASSWORD']

    def test_00_aa_setup_bfd_bgp_ospf_neighbor_scale(self):
        self.step.genStep("Power off and power on the Spirents")
        vsphere_cli = VsphereCli(self.vsphere_ip_addr, self.vsphere_username, self.vsphere_passwd)
        vsphere_cli.create_session()
        for vm in self.drive_data['spirent_names']:
            vsphere_cli.power_off_vm(vm)
        time.sleep(15)
        for vm in self.drive_data['spirent_names']:
            vsphere_cli.power_on_vm(vm)
        vsphere_cli.close_session()

        self.add_segments(self.all_segments[1:])
        self.segments = self.get_segments()
        self.step.genInfo("Available segments: %s" % self.segments)
        assert_true(all(seg in [seg_details['name'] for seg_details in self.segments] for seg in self.all_segments), "Unable to find added segment")
        self.removeBIO()
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, self.labels_data)
        self.__updateDeployment()
        self.enableSubnetSharing_vrf([self.sp_b])
        self.createBIO_vrf()
        self.applyBIO(BIO=self.BIO, sps=[self.sp_b, self.sp_a1])

        self.step.genStep('Allow ospf and bgp on the route map %s on the appliance %s.' % (self.default_subsh_rtmap, self.sp_b['name']))
        rt_maps = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.sp_b)
        rt_maps[self.default_subsh_rtmap]['prio'][self.drive_data["default_subsh_rtmap_prio"][1]]['set']['action'] = "permit"
        rt_maps[self.default_subsh_rtmap]['prio'][self.drive_data["default_subsh_rtmap_prio"][2]]['set']['action'] = "permit"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, rt_maps, self.sp_b)

        for segment in self.all_segments:
            self.step.genStep("Enable BFD globally on appliance %s on segment %s" % (self.sp_b['name'], segment))
            self.enable_bfd_globally(self.sp_b, segment=segment, min_tx=300, min_rx=300, multiplier=3)

        for segment in self.all_segments:
            self.step.genStep("Verify that BFD got enabled globally on appliance %s on segment %s" % (self.sp_b['name'], segment))
            self.verify_global_bfd_config(self.sp_b, segment=segment, enable=True, min_tx=300, min_rx=300, multiplier=3)

    def __updateDeployment(self):
        dep_profile_sp_b = applianceGetBySp(RestURL.DEPLOYMENT, self.sp_b)
        vrf_zone_map = getGmsRestSession(GmsRestURL.VRF_ZONES_MAP)
        for intf_data in dep_profile_sp_b['modeIfs']:
            if intf_data['ifName'] == self.ecvb_lan_intfs[0]:
                loop_cnt = 0
                for vlan_id, ip in self.ecvb_sub_intf_ip_of_vlan_id.items():
                    vrf_id = int([x['id'] for x in self.segments if x['name'] == self.drive_data['vlan_vrfs'][loop_cnt]][0])
                    vrf_zone_id = vrf_zone_map[str(vrf_id)]['0']['id']
                    intf_data['applianceIPs'].append({"ip": ip,
                                                      "mask": 24,
                                                      "wanNexthop": ("0.0.0.0"),
                                                      "dhcp": False,
                                                      "lanSide": True,
                                                      "wanSide": False,
                                                      "label": "",
                                                      "harden": 0,
                                                      "behindNAT": "none",
                                                      "maxBW": {},
                                                      "zone": vrf_zone_id,
                                                      "comment": "",
                                                      "vrf": vrf_id,
                                                      "proxy_arp": False,
                                                      "vlan": int(vlan_id)})
                    loop_cnt += 1
            if intf_data['ifName'] == self.ecvb_intfs[0]:
                intf_data['applianceIPs'][0]['label'] = list(self.labels_data['wan'].keys())[0]
            if intf_data['ifName'] == self.ecvb_intfs[1]:
                intf_data['applianceIPs'][0]['label'] = list(self.labels_data['wan'].keys())[1]
        self.step.genStep("Configuring sub-interfaces with vlan-ids %s on %s interface on %s" % (self.ecvb_lan0_vlan_ids, self.ecvb_lan_intfs[0], self.sp_b['name']))
        self.step.genStep("Configuring labels on wan interfaces on %s" % self.sp_b['name'])
        appliancePostBySp(RestURL.DEPLOYMENT, dep_profile_sp_b, self.sp_b)

        dep_profile_sp_a1 = applianceGetBySp(RestURL.DEPLOYMENT, self.sp_a1)
        for intf_data in dep_profile_sp_a1['modeIfs']:
            if intf_data['ifName'] == self.ecva1_intfs[0]:
                intf_data['applianceIPs'][0]['label'] = list(self.labels_data['wan'].keys())[0]
            if intf_data['ifName'] == self.ecva1_intfs[1]:
                intf_data['applianceIPs'][0]['label'] = list(self.labels_data['wan'].keys())[1]
        self.step.genStep("Configuring labels on wan interfaces on %s" % self.sp_a1['name'])
        appliancePostBySp(RestURL.DEPLOYMENT, dep_profile_sp_a1, self.sp_a1)

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

