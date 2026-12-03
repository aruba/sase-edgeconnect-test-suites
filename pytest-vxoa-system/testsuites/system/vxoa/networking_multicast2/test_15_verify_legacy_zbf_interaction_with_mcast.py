import pytest
from conftest import assert_false, assert_true
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_multicast2_temp import SystemVxoaMulticast2Temp


pytestmark = [
    pytest.mark.systemtest_multicast2,
    pytest.mark.test_15_verify_legacy_zbf_interaction_with_mcast
]
class Test15VerifyLegacyZbfInteractionWithMcast(SystemVxoaVrfMulticast2Temp, TestCase):
    """
    Validate Legacy ZBF interaction with multicast stream
    VXOA-62068  Validate Legacy ZBF interaction with multicast stream
    author: lab_user
    """

    def init(self):
        self.zones = ['LAN', 'OL_Zone']
        self.intfs_ecva = ['lan2']
        self.intfs_ecvb = ['lan0']
        self.priority_in_map = '10'
        self.traffic_src_sess = self.tgs[2]['tgsess']
        self.traffic_dst_sess = self.tgs[3]['tgsess']

    def verify_flows(self):
        self.step.genStep("Verify flow details on %s" % self.sps[0]['name'])
        self.flow_count = 1
        self.flow_index = 0
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[0], port=5001,
                                  multiple_details=True, expected_flow_details=self.expected_flow_details_ecva))
        self.step.genStep("Verify flow details on %s" % self.sps[1]['name'])
        self.flow_count = 2
        self.flow_index = 0
        if not self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                    multiple_details=True, expected_flow_details=self.expected_flow_details_ecvb_1):
            self.flow_index = 1
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                      multiple_details=True, expected_flow_details=self.expected_flow_details_ecvb_1))
            self.flow_index = 0
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                      multiple_details=True, expected_flow_details=self.expected_flow_details_ecvb_2))
        else:
            self.flow_index = 1
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                      multiple_details=True, expected_flow_details=self.expected_flow_details_ecvb_2))

    def test_15_verify_legacy_zbf_interaction_with_mcast(self):
        self.step.genStep("Disable End-to-End Zone Based Firewall (will be using legacy zoning method)")
        self.enable_e2e_zbf(enable=False)
        self.add_zones(self.zones)
        all_zones = self.get_zones()
        self.zone_ids = {}
        for key, zone_data in list(all_zones.items()):
            for zone in self.zones:
                if zone_data["name"] == zone:
                    self.zone_ids[zone] = key
                    break
        primary_intfs = ['wan0', 'wan1']
        sps0_intfs = self.interfaces[self.sps[0]['name']]
        wan0_idx = sps0_intfs.index('wan0')
        wan0_label = self.labels[self.sps[0]['name']][wan0_idx]
        wan1_idx = sps0_intfs.index('wan1')
        wan1_label = self.labels[self.sps[0]['name']][wan1_idx]
        pri_label_ids = self.get_label_ids(labels=[wan0_label, wan1_label])
        bkp_label_ids = []
        lbo_pri_label_ids = []
        lbo_bkp_label_ids = []
        self.BIOdetail = {'name': self.BIO1,
                     'wanPorts': {"primary": pri_label_ids, "backup": bkp_label_ids},
                     'boostTraffic': True,
                     'zoneId': self.zone_ids[self.zones[1]],
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": lbo_pri_label_ids, "backup": lbo_bkp_label_ids}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(BIO=self.BIO1, sps=[self.sps[0], self.sps[1]])

        """
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ['1', '2'], "backup": []},
                     'boostTraffic': True,
                     'zoneId': zone_id,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": ["2"], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.BIO1, sps=[self.sps[0], self.sps[1]])
        """

        self.step.genStep("Update deployment profile on appliances %s and %s" % (self.sps[0]['name'], self.sps[1]['name']))
        self.update_deployment_profile(self.sps[0], interfaces=self.intfs_ecva, all_update=False, zone_update=True,
                                       zones=[self.zones[0]])
        self.update_deployment_profile(self.sps[1], interfaces=self.intfs_ecvb, all_update=False, zone_update=True,
                                       zones=['Default'])

        self.step.genStep("Add Security Policy in appliances %s and %s" % (self.sps[0]['name'], self.sps[1]['name']))
        self.addSecurityPolicy(self.sps[0], src_zone=self.zones[0], dst_zone=self.zones[1], action="allow",
                               priority=self.priority_in_map)
        self.addSecurityPolicy(self.sps[1], src_zone=self.zones[1], dst_zone="Default", action="allow",
                               priority=self.priority_in_map)

        self.step.genStep("Enable multicast and ecva-lan2-ip (%s) as rp on %s and %s" % (self.tb_para['ecva-lan2-ip'], self.sps[0]['name'], self.sps[1]['name']))
        self.config_multicast(sp=self.sps[0], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan2", "wan0"])
        self.config_multicast(sp=self.sps[1], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"])

        self.step.genStep("Join multicast group %s from %s" % (self.mcast_group, self.tgs[3]['name']))
        self.mcast_grp_join(self.tgs[3]['tgsess'], self.mcast_group)
        time.sleep(60)

        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[1]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[1], route_list)
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[0]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'}]
        self.verify_mcast_routes(self.sps[0], route_list)

        self.step.genStep("Start multicast stream for group %s" % self.mcast_group)
        self.send_mcast_traffic(self.tgs[2]['tgsess'], mcast_group=self.mcast_group, timeout=10)
        #self.sendallTraffic(src=self.traffic_src2, dst=self.traffic_dst3, ping=True, tcp_ports=[], udp_ports=[])

        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[0]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'},
                     {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2', 'outIntfList': 'pim1'}]
        self.verify_mcast_routes(self.sps[0], route_list, iterations=100)
        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[1]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'},
                     {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'] , 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[1], route_list, iterations=100)

        # TBA: write method for parsing sh piml adjacency and verify on ecva and ecvb

        self.flow_src_ip = self.tb_para['tga3-eth1']
        src_zone_id = self.get_zone_id_from_sp(self.sps[0], zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_from_sp(self.sps[0], zone_name=self.zones[1])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[1] + " (" + str(dst_zone_id) + ")"
        map_name = self.zones[0] + " to " + self.zones[1] + " (" + str(src_zone_id) + "_" + str(dst_zone_id) + ")"
        self.expected_flow_details_ecva = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'lan2'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "to_%s_%s" % (self.sps[1]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name', 'value': map_name},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map', 'value': self.priority_in_map}]
        src_zone_id = self.get_zone_id_from_sp(self.sps[1], zone_name=self.zones[1])
        dst_zone_id = self.get_zone_id_from_sp(self.sps[1], zone_name="Default")
        src_zone = self.zones[1] + " (" + str(src_zone_id) + ")"
        dst_zone = "Default" + " (" + str(dst_zone_id) + ")"
        map_name = self.zones[1] + " to " + "Default" + " (" + str(src_zone_id) + "_" + str(dst_zone_id) + ")"
        self.expected_flow_details_ecvb_1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': 'None'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ''}]
        self.expected_flow_details_ecvb_2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': 'None'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'MULTICAST PIM'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name', 'value': map_name},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map', 'value': self.priority_in_map}]
        self.verify_flows()

    def tearDown(self):
        # Stop traffic stream on src tg and igmp join on receiver tg
        self.abortTraffic()
        self.step.genStep("Disable pim and igmp on interfaces")
        self.unconfig_multicast(sp=self.sps[0], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan2", "wan0"])
        self.unconfig_multicast(sp=self.sps[1], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"])
        self.step.genStep("Restore the BIO back to what it was configured in setup testcase")
        self.BIOdetail['zone_id'] = "0"
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(BIO=self.BIO1, sps=[self.sps[0], self.sps[1]])
        # TBA: write a method for deleting zones/security policies and call it here

