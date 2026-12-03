import pytest
from conftest import assert_false, assert_true
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_multicast2_temp import SystemVxoaMulticast2Temp


pytestmark = [
    pytest.mark.systemtest_multicast2,
    pytest.mark.test_17_verify_mcast_replication_with_primary_to_backup_tunnel_switchover
]
class Test17VerifyMcastReplicationWithPrimaryToBackupTunnelSwitchover(SystemVxoaMulticast2Temp, TestCase):
    """
    Validate primary to back up tunnel switchover and vice versa for multicast stream (path conditioning)
    VXOA-62070 Validate primary to back up tunnel switchover and vice versa for multicast stream (path conditioning)
    author: lab_user
    """

    def init(self):
        self.traffic_src_sess = self.tgs[2]['tgsess']
        self.traffic_dst_sess = self.tgs[3]['tgsess']
        self.wanemsession = createWanemCliSession()

    def verify_flows(self):
        self.step.genStep("Verify flow details on %s" % self.sps[0]['name'])
        self.flow_count = 1
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[0], port=5001,
                                          multiple_details=True, expected_flow_details=self.expected_flow_details_ecva))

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

    def test_17_verify_mcast_replication_with_primary_to_backup_tunnel_switchover(self):
        self.step.genStep("Enable multicast and ecva-lan2-ip (%s) as rp on %s and %s" %
                          (self.tb_para['ecva-lan2-ip'], self.sps[0]['name'], self.sps[1]['name']))
        self.config_multicast(sp=self.sps[0], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan2", "wan0"])
        self.config_multicast(sp=self.sps[1], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"])

        self.step.genStep("Join multicast group %s from %s" % (self.mcast_group, self.tgs[3]['name']))
        self.mcast_grp_join(self.tgs[3]['tgsess'], self.mcast_group)
        # Wait for 60 seconds for routes to get populated
        time.sleep(60)
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[0]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'}]
        self.verify_mcast_routes(self.sps[0], route_list)
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[1]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[1], route_list)

        self.step.genStep("Start multicast stream for group %s" % self.mcast_group)
        self.send_mcast_traffic(self.tgs[2]['tgsess'], mcast_group=self.mcast_group, timeout=10)
        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[0]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'},
                     {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2', 'outIntfList': 'pim1'}]
        self.verify_mcast_routes(self.sps[0], route_list)
        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[1]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'},
                      {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[1], route_list)

        # TBA: write method for parsing sh piml adjacency and verify on ecva and ecvb

        # Verify flow details
        self.expected_flow_details_ecva = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': self.interfaces[self.sps[0]['name']][2]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "to_%s_%s" % (self.sps[1]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'}]
        self.expected_flow_details_ecvb_1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': "MULTICAST PIM"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'}]
        self.expected_flow_details_ecvb_2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'}]
        self.flow_src_ip = self.tb_para['tga3-eth1']
        self.verify_flows()

        # Bring down primary tunnel interface
        self.wanemsession.execute("ifdown eth1")

        # TBA: Verify traffic takes backup tunnel
        time.sleep(30)
        # If traffic is taking backup tunnel then flows will be active even now
        self.verify_flows()

    def tearDown(self):
        # Bring up the primary tunnel interface
        self.wanemsession.execute("ifup eth1")
        # Stop traffic stream on src tg and igmp join on receiver tg
        self.abortTraffic()
        self.unconfig_multicast(sp=self.sps[0], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan2", "wan0"])
        self.unconfig_multicast(sp=self.sps[1], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"])
