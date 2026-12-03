import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_bgp_ipv6_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6,
    pytest.mark.test_00_aa_setup_bgp_ipv6
]
class TestAaSetupBgpIPv6(SystemVxoaBgpIPv6, TestCase):
    """
    Setup testcase for BGP IPv6.

    Steps:
    1. Create labels and apply.
    2. Create overlay and apply.
    3. Configure IPv6 on ECVA and ECVB deployment.
    4. Add subinterface on ECVB.
    5. Config IPv6 interfaces on VRs.
    6. Add IPv6 static routes on ECVA and ECVB.
    7. Add IPv6 static routes on VRs.
    8. Allow bgp routes on ECVA and ECVB subnet share out route map.
    9. Allow bgp routes on ECVB default bgp out route map.
    10. Add Routes on ECVA and VR5 to reach each other.
    11. Enable IPv6 unicast on VRs

    Test bed: SQA_Auto_VRF6

    Category/group: Routing
    Feature: BGP IPv6
    author: npadala
    """
    def init(self):
        self.BIO = self.drive_data["BIO"][0]
        self.vr_names = self.drive_data['vrs'][1:7]
        self.vrs = createSpecificVRInfo(self.vr_names)

    def test_00_aa_setup_bgp_ipv6(self):
        labels_data = {"wan": {"1": {"name": "MPLS1", "active": True, "topology": 0}, "2": {"name": "INET1", "active": True, "topology": 0}, "3": {"name": "LTE", "active": True, "topology": 2},
                               "6": {"name": "INET2", "active": True, "topology": 0}, "7": {"name": "MPLS2", "active": True, "topology": 0}},
                       "lan": {"4": {"name": "Voice", "active": True, "topology": 0}, "5": {"name": "Data", "active": True, "topology": 0}}}
        self.removeBIO()
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, labels_data)
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.ecva, interfaces=self.drive_data['ecva_interfaces'], labels=self.drive_data['ecva_labels'])
        self.update_deployment_profile_vrf(self.ecvb, interfaces=self.drive_data['ecvb_interfaces'], labels=self.drive_data['ecvb_labels'])

        deployment_data = applianceGetBySp(RestURL.DEPLOYMENT, self.ecva)
        self.step.genStep("Update wan2 IPs, nexthop with IPv6 IPs on %s deployment" % self.ecva['name'])
        for i, intfc in enumerate(deployment_data['modeIfs']):
            if intfc['ifName'] == 'wan2':
                deployment_data['modeIfs'][i]['applianceIPs'][0]['ip'] = self.drive_data['ecva_wan2_ipv6'][0].split("/")[0]
                deployment_data['modeIfs'][i]['applianceIPs'][0]['mask'] = self.drive_data['ecva_wan2_ipv6'][0].split("/")[1]
                deployment_data['modeIfs'][i]['applianceIPs'][0]['wanNexthop'] = self.drive_data['vr2_g1_ipv6'][0].split("/")[0]
        appliancePostBySp(RestURL.DEPLOYMENT, deployment_data, self.ecva)

        self.add_sub_interface(self.ecvb, self.drive_data['ecvb_interfaces'][4],
                               self.drive_data['ecvb_lan1.10_ipv6'][0].split("/")[0],
                               vlan='10', mask=self.drive_data['ecvb_lan1.10_ipv6'][0].split("/")[1],
                               wanNexthop=self.drive_data['vr4_g1.10_ipv6'][0].split("/")[0])

        deployment_data = applianceGetBySp(RestURL.DEPLOYMENT, self.ecvb)
        self.step.genStep("Update lan2, wan2 IPs, nexthop with IPv6 IPs on %s deployment" % self.ecvb['name'])
        for i, intfc in enumerate(deployment_data['modeIfs']):
            if intfc['ifName'] == 'lan2':
                deployment_data['modeIfs'][i]['applianceIPs'][0]['ip'] = self.drive_data['ecvb_lan2_ipv6'][0].split("/")[0]
                deployment_data['modeIfs'][i]['applianceIPs'][0]['mask'] = self.drive_data['ecvb_lan2_ipv6'][0].split("/")[1]
                deployment_data['modeIfs'][i]['applianceIPs'][0]['wanNexthop'] = self.drive_data['vr5_g1_ipv6'][0].split("/")[0]
            if intfc['ifName'] == 'wan2':
                deployment_data['modeIfs'][i]['applianceIPs'][0]['ip'] = self.drive_data['ecvb_wan2_ipv6'][0].split("/")[0]
                deployment_data['modeIfs'][i]['applianceIPs'][0]['mask'] = self.drive_data['ecvb_wan2_ipv6'][0].split("/")[1]
                deployment_data['modeIfs'][i]['applianceIPs'][0]['wanNexthop'] = self.drive_data['vr7_g1_ipv6'][0].split("/")[0]
        appliancePostBySp(RestURL.DEPLOYMENT, deployment_data, self.ecvb)

        self.confIPv6Intfcs(self.vrs[0], 'g1', self.drive_data['vr2_g1_ipv6'][0])
        self.confIPv6Intfcs(self.vrs[0], 'g2', self.drive_data['vr2_g2_ipv6'][0])
        self.confIPv6Intfcs(self.vrs[1], 'g1', self.drive_data['vr3_g1_ipv6'][0])
        self.confIPv6Intfcs(self.vrs[2], 'g1', self.drive_data['vr4_g1.10_ipv6'][0], vlan_id=10)
        self.confIPv6Intfcs(self.vrs[3], 'g1', self.drive_data['vr5_g1_ipv6'][0])
        self.confIPv6Intfcs(self.vrs[5], 'g1', self.drive_data['vr7_g1_ipv6'][0])

        self.addIPv6StaticRoutesOnSp(self.ecva, prefixes=self.ecva_default_seg_ipv6_static_rts)
        self.addIPv6StaticRoutesOnSp(self.ecvb, prefixes=self.ecvb_default_seg_ipv6_static_rts)
        self.confIPv6StaticRtsInVr(self.vrs[1], [{'route': x, 'nh': 'Null0'} for x in self.vr3_ipv6_static_rts])
        self.confIPv6StaticRtsInVr(self.vrs[2], [{'route': x, 'nh': 'Null0'} for x in self.vr4_ipv6_static_rts])
        self.confIPv6StaticRtsInVr(self.vrs[3], [{'route': x, 'nh': 'Null0'} for x in self.vr5_ipv6_static_rts])
        self.confIPv6StaticRtsInVr(self.vrs[4], [{'route': x, 'nh': 'Null0'} for x in self.vr6_ipv6_static_rts])
        self.confIPv6StaticRtsInVr(self.vrs[5], [{'route': x, 'nh': 'Null0'} for x in self.vr7_ipv6_static_rts])

        self.createBIO_vrf()
        self.applyBIO(BIO=self.BIO, sps=[self.ecva, self.ecvb])

        self.step.genStep('Allow bgp on the route map %s on the appliance %s.' % (self.default_seg_subsh_rtmap, self.ecvb['name']))
        rt_maps = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.ecvb)
        rt_maps[self.default_seg_subsh_rtmap]['prio']['65535']['set']['action'] = "permit"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, rt_maps, self.ecvb)

        self.step.genStep('Allow bgp on the route map %s on the appliance %s.' % (self.peer_rtmap_outbound, self.ecvb['name']))
        rt_maps = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_BGP_OUT, self.ecvb)
        rt_maps[self.peer_rtmap_outbound]['prio']['65535']['set']['action'] = "permit"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_BGP_OUT, rt_maps, self.ecvb)

        self.step.genStep('Allow bgp on the route map %s on the appliance %s.' % (self.default_seg_subsh_rtmap, self.ecva['name']))
        rt_maps = applianceGetBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, self.ecva)
        rt_maps[self.default_seg_subsh_rtmap]['prio']['65535']['set']['action'] = "permit"
        appliancePostBySp(RestURL.ROUTE_REDIST_MAP_SS_OUT, rt_maps, self.ecva)

        self.step.genStep("Add static route '%s' on %s %s segment to reach %s for BGP over multi-hop" %
                          ((self.drive_data['vr3_g1_ipv6'][0].split("::")[0] + '::/64'), self.ecva['name'],
                           self.default_segment, self.vrs[0]['name']))
        self.addIPv6StaticRoutesOnSp(self.ecva, segment="Default",
                                     prefixes=[self.drive_data['vr3_g1_ipv6'][0].split("::")[0] + '::/64'],
                                     nexthop=self.drive_data['vr2_g1_ipv6'][0].split("/")[0])
        self.step.genStep("Add static route '%s' on %s to reach %s for BGP over multi hop" %
                          (self.drive_data['ecva_wan2_ipv6'][0].split("::")[0] + '::/64', self.vrs[0]['name'],
                           self.ecva['name']))
        self.confIPv6StaticRtsInVr(self.vrs[0],
                                   [{'route': self.drive_data['ecva_wan2_ipv6'][0].split("::")[0] + '::/64',
                                     'nh': self.drive_data['vr2_g2_ipv6'][0].split("/")[0]}])

        self.step.genStep("Enable IPv6 routing on Cisco Vrs: %s" % self.vr_names)
        for vr in self.vrs:
            vr['vr_sess'].execute("conf t")
            vr['vr_sess'].execute("ipv6 unicast-routing")
            vr['vr_sess'].execute("end")
            vr['vr_sess'].execute("write mem")

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genStep("Close VR sessions.")
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

