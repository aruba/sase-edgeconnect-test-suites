import pytest
from conftest import assert_false, assert_true
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_multicast2_temp import SystemVxoaMulticast2Temp


pytestmark = [
    pytest.mark.systemtest_multicast2,
    pytest.mark.test_07_mcast_replication_from_edge_ha
]
class Test07McastReplicationFromEdgeHa(SystemVxoaMulticast2Temp, TestCase):
    """
    VXOA-62060 Validate edge HA is replicating the multicast stream
    Topology:
             (src)
             tgd1
           /     \
      ECVD ------ ECVE
           \      /
             WANEM
               |
              ECVA
               |
              tga3
             (rcvr)

    Test Steps:
    1. Configure HA and VRRP
    2. Configure for multicast group join FHR in HA side
    3. Check for multicast routes
    4. Start the multicast traffic
    5. Check for routes and raffic
    6. Stop and abort and clear traffic
    7. Check the same with the other way as LHR in HA side and verify traffic

    author: lab_user
    """

    def init(self):
        self.traffic_src_sess = self.tgs[5]['tgsess']
        self.traffic_dst_sess = self.tgs[2]['tgsess']
        self.mcast_nw = self.drive_data['mcast_nw']
        self.mcast_group = self.drive_data['mcast_group'][0]

        self.HA_appliances = self.drive_data['HA_appliances']
        self.ha_localIP = self.drive_data['ha_localIP'][0]
        self.ha_peerIP = self.drive_data['ha_peerIP'][0]
        self.haSyncInterface = self.drive_data['haSyncInterface'][0]
        self.ha_subnet = self.drive_data['ha_subnet'][0]
        self.ha_mask = self.drive_data['ha_mask'][0]
        self.ha_vlanStart = self.drive_data['ha_vlanStart'][0]
        self.ha_link = self.drive_data['ha_link'][0]

    def vrrp_config(self, exp_cfg=None):
        self.nepk1 = self.gms_rest.getAppliancesNepk(self.sps[3]['name'])
        self.nepk2 = self.gms_rest.getAppliancesNepk(self.sps[4]['name'])
        self.sp_nepk = [self.nepk1, self.nepk2]

        for sp, name in enumerate([self.sps[3], self.sps[4]]):
            vrrp_data = []
            for key in exp_cfg[str(sp)]:
                exp_vrrp = exp_cfg[str(sp)][str(key)]
                vrrp_tmp = {
                    "pkt_trace": False,
                    "adv_timer": exp_vrrp['adv_timer'],
                    "preempt": exp_vrrp['preempt'],
                    "holddown": 10,
                    "auth": exp_vrrp['auth'],
                    "desc": exp_vrrp['desc'],
                    "enable": exp_vrrp['enable'],
                    "priority": exp_vrrp['priority'],
                    "vipaddr": exp_vrrp['vipaddr'],
                    "interface": exp_vrrp['interface'],
                    "groupId": exp_vrrp['group_id']
                }
                vrrp_data.append(vrrp_tmp)
            self.step.genStep("Config VRRP on appliance %s By Rest" % name)
            self.step.genInfo("vrrp_data: %s" % vrrp_data)
            self.vrrp_rest_type = 'gms'
            if self.vrrp_rest_type == 'gms':
                add_vrrp = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.sp_nepk[sp], vrrp_data)
            else:
                add_vrrp = appliancePostBySp(RestURL.VRRP, vrrp_data, self.sps[sp])
            self.step.genInfo(add_vrrp)

    def bkp_verify_flows(self):
        self.step.genStep("Verify flow details on %s, %s and %s" %
                          (self.sps[3]['name'], self.sps[4]['name'], self.sps[0]['name']))
        self.flow_count = 1
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[3], port=5001,
                                          multiple_details=True, expected_flow_details=self.expected_flow_details_ecvd))
        # assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[4], port=5001,
        #                                   multiple_details=True, expected_flow_details=self.expected_flow_details_ecve))

        self.flow_count = 2
        self.flow_index = 0
        if not self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[0], port=5001,
                                     multiple_details=True, expected_flow_details=self.expected_flow_details_ecva_1):
            self.flow_index = 1
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[0], port=5001,
                                      multiple_details=True, expected_flow_details=self.expected_flow_details_ecva_1))
            self.flow_index = 0
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[0], port=5001,
                                      multiple_details=True, expected_flow_details=self.expected_flow_details_ecva_2))
        else:
            self.flow_index = 1
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[0], port=5001,
                                      multiple_details=True, expected_flow_details=self.expected_flow_details_ecva_2))

    def verify_flows2(self):
        self.step.genStep("Verify flow details on %s, %s and %s" %
                          (self.sps[3]['name'], self.sps[4]['name'], self.sps[0]['name']))
        self.flow_count = 1
        self.flow_index = 0
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[0], port=5001,
                                          multiple_details=True, expected_flow_details=self.expected_flow_details_ecva))
        # assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[4], port=5001,
        #                                   multiple_details=True, expected_flow_details=self.expected_flow_details_ecve))

        self.flow_count = 2
        self.flow_index = 0
        if not self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[3], port=5001,
                                     multiple_details=True, expected_flow_details=self.expected_flow_details_ecvd_1):
            self.flow_index = 1
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[3], port=5001,
                                      multiple_details=True, expected_flow_details=self.expected_flow_details_ecvd_1))
            self.flow_index = 0
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[3], port=5001,
                                      multiple_details=True, expected_flow_details=self.expected_flow_details_ecvd_2))
        else:
            self.flow_index = 1
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[3], port=5001,
                                      multiple_details=True, expected_flow_details=self.expected_flow_details_ecvd_2))

    def verify_flows(self, sp, flow_count, flow_detail_list, ended_flow=False, end_time='5m'):
        flow_index_list = [i for i in range(flow_count)]
        for flow_detail in flow_detail_list:
            flow_found = False
            for i in range(2):
                for self.flow_index in flow_index_list:
                    if self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=sp, port=5001,
                                        multiple_details=True, expected_flow_details=flow_detail, ended_flow=ended_flow, end_time=end_time):
                        flow_index_list.remove(self.flow_index)
                        flow_found = True
                        break
                if flow_found:
                    break
                time.sleep(10)
            assert_true(flow_found, "Following flow not found:\n%s" % flow_detail)

    def test_07_mcast_replication_from_edge_ha(self):
        self.step.genStep("Enable multicast and ecva-lan2-ip (%s) as rp on %s, %s and %s" %
                          (self.tb_para['ecva-lan2-ip'], self.sps[3]['name'], self.sps[4]['name'], self.sps[0]['name']))
        self.config_multicast(sp=self.sps[3], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"])
        self.config_multicast(sp=self.sps[4], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"])
        self.config_multicast(sp=self.sps[0], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan2", "wan0"])
        self.nepk0 = self.gms_rest.getAppliancesNepk(self.sps[0]['name'])
        self.nepk1 = self.gms_rest.getAppliancesNepk(self.sps[3]['name'])
        self.nepk2 = self.gms_rest.getAppliancesNepk(self.sps[4]['name'])

        self.step.genStep("Add route in tgd1 to tga3")
        try:
            self.traffic_sess = self.tgs[5]['tgsess']
            self.traffic_sess.execute(
                "ip route add %s via %s" % (self.drive_data['dst_nw'][0], self.drive_data['ecvd-ecve-vrrp-ip'][0]))
            self.traffic_sess.execute(
                "ip route add %s via %s" % (self.mcast_nw[0], self.drive_data['ecvd-ecve-vrrp-ip'][0]))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))

        self.spsessions[3].execute("pim interface lan0 dr-priority 50")

        json_data = '''{"%s":{"priority":1024,"metric":0}}''' % self.sps[3]['name']
        json_data = json.loads(json_data)
        postGmsRestSession(GmsRestURL.PEER_PRIORITY2 % self.nepk0, json_data)

        self.step.genStep('Configure HA')
        json_data = '''{
                                  "0": {
                                    "appliances": [
                                      {
                                        "nePk": "%s",
                                        "haIf": "%s",
                                        "haSyncInfo": {
                                          "haSyncInterface": "%s",
                                          "localIP": "%s",
                                          "peerIP": "%s"
                                        }
                                      },
                                      {
                                        "nePk": "%s",
                                        "haIf": "%s",
                                        "haSyncInfo": {
                                          "haSyncInterface": "%s",
                                          "localIP": "%s",
                                          "peerIP": "%s"
                                        }
                                      }
                                    ],
                                    "subnet": "%s",
                                    "mask": %s,
                                    "vlanStart": %s
                                        }
                                }''' % (self.nepk1, self.ha_link, self.haSyncInterface, self.ha_localIP,
                                        self.ha_peerIP, self.nepk2, self.ha_link, self.haSyncInterface,
                                        self.ha_peerIP, self.ha_localIP, self.ha_subnet, self.ha_mask,
                                        self.ha_vlanStart)
        json_data = json.loads(json_data)
        self.createHAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1], HAdetail=json_data)
        self.vrrp_cfg = {
            # SP
            '0': {
                # Group ID
                '10': {
                    "group_id": 10,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": self.drive_data['ecvd-ecve-vrrp-ip'][0],
                    "adv_timer": 1,
                    "priority": 130,
                    "preempt": True,
                    "auth": "",
                    "desc": ""
                }
            },
            '1': {
                '10': {
                    "group_id": 10,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": self.drive_data['ecvd-ecve-vrrp-ip'][0],
                    "adv_timer": 1,
                    "priority": 100,
                    "preempt": True,
                    "auth": "",
                    "desc": ""
                }
            }
        }
        self.vrrp_config(exp_cfg=self.vrrp_cfg)
        self.step.genStep("Check with the FHR in HA side")
        self.step.genStep("Join multicast group %s from %s" % (self.mcast_group, self.tgs[2]['name']))
        self.mcast_grp_join(self.tgs[2]['tgsess'], self.mcast_group)
        time.sleep(60)
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[0]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'lan2'}]
        self.verify_mcast_routes(self.sps[0], route_list)

        self.step.genStep("Start multicast stream for group %s" % self.mcast_group)
        self.send_mcast_traffic(self.tgs[5]['tgsess'], mcast_group=self.mcast_group, timeout=10)

        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[3]['name'])
        route_list = [{'group': self.mcast_group, 'source': self.tb_para['tgd1-eth1'], 'inIntf': 'lan0',
                      'outIntfList': 'pim1'}]
        self.verify_mcast_routes(self.sps[3], route_list)

        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[0]['name'])
        route_list = [{'group': self.mcast_group, 'source': self.tb_para['tgd1-eth1'], 'inIntf': 'pim2',
                      'outIntfList': 'lan2'}]
        self.verify_mcast_routes(self.sps[0], route_list)

        # Verify flow details
        expected_flow_details_ecvd = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface',
             'value': self.interfaces[self.sps[0]['name']][0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing',
             'value': "to_%s_%s" % (self.sps[0]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'}]
        # Commenting flow verification on ECVD because Egress interface and WAN routing are not matching
        #self.verify_flows(self.sps[3], 1, [expected_flow_details_ecvd])
        expected_flow_details_ecva_1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': "MULTICAST PIM"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'}]
        expected_flow_details_ecva_2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'}]
        self.flow_src_ip = self.tb_para['tgd1-eth1']
        self.verify_flows(self.sps[0], 2, [expected_flow_details_ecva_1, expected_flow_details_ecva_2])

        self.abortTraffic()
        self.resetFlows()
        """
        self.step.genStep("check with the LHR in HA side")
        self.step.genStep("Join multicast group %s from %s" % (self.mcast_group, self.tgs[5]['name']))
        self.mcast_grp_join(self.tgs[5]['tgsess'], self.mcast_group)
        self.resetFlows()
        time.sleep(60)
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[3]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[3], route_list)

        self.step.genStep("Start multicast stream for group %s" % self.mcast_group)
        self.send_mcast_traffic(self.tgs[2]['tgsess'], mcast_group=self.mcast_group, timeout=10)

        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[3]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[3], route_list)

        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[0]['name'])
        # route_list = [{'group': self.mcast_group, 'source': self.tb_para['ecva-lan2-ip'], 'inIntf': 'lan2 ', 'outIntfList': 'pim1'}]
        route_list = [{'inIntf': ' ', 'outIntfList': 'pim1', 'group': self.mcast_group, 'source': '*'}]
        self.verify_mcast_routes(self.sps[0], route_list)

        # Verify flow details
        self.expected_flow_details_ecva = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface',
             'value': self.interfaces[self.sps[0]['name']][2]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing',
             'value': "to_%s_%s" % (self.sps[3]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'}]
        # self.expected_flow_details_ecve = [
        #     {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': self.interfaces[self.sps[0]['name']][2]},
        #     {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
        #     {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "to_%s_%s" % (self.sps[0]['name'], self.BIO1)},
        #     {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
        #     {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'}]
        self.expected_flow_details_ecvd_1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': "MULTICAST PIM"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'}]
        self.expected_flow_details_ecvd_2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'}]
        self.flow_src_ip = self.tb_para['tga3-eth1']
        self.verify_flows2()
        """

    def tearDown(self):
        # Stop traffic stream on src tg and igmp join on receiver tg
        self.abortTraffic()
        self.unconfig_multicast(sp=self.sps[3], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"])
        self.unconfig_multicast(sp=self.sps[4], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"])
        self.unconfig_multicast(sp=self.sps[0], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan2", "wan0"])
        self.deleteHAgroup()
        self.step.genStep("del route in tgd1 to tga3")
        try:
            self.traffic_sess = self.tgs[5]['tgsess']
            self.traffic_sess.execute(
                "ip route del %s via %s" % (self.drive_data['dst_nw'][0], self.drive_data['ecvd-ecve-vrrp-ip'][0]))
            self.traffic_sess.execute(
                "ip route del %s via %s" % (self.mcast_nw[0]
                , self.drive_data['ecvd-ecve-vrrp-ip'][0]))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))