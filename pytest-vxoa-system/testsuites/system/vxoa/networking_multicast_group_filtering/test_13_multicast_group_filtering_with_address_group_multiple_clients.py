import pytest
from conftest import assert_false, assert_true
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


# from templates.vxoa.system_vxoa_multicast2_temp import SystemVxoaMulticast2Temp


pytestmark = [
    pytest.mark.test_multicast_group_filtering,
    pytest.mark.test_13_multicast_group_filtering_with_address_group_multiple_clients
]
class Test13MulticastGroupFilteringChangeOfAddressGroupMultipleClients(SystemVxoaMulticast2Temp, TestCase):
    """
    VXOA-61802: Validate the multicast group filtering with changes in address group from one included
    address group to another excluded group with multiple clients on the fly with stream replication to
    multiple sites with Ecorg appliance as both RP and FHR
    1. Configure the Address group to allow the multicast traffic group with multiple clients
    2. Configure multicast with the group filtering enabled
    3. Start multicast join
    4. Verify multicast routes
    5. Start multicast traffic
    6. Check routes and verify traffic
    7. Configure the multicast traffic group with address group with exclude list
    8. check routes and verify traffic
    9. Configure the multicast traffic group with address group with include list
    10. Check and verify traffic
    Features covered: Multicast group filtering, PIM, IGMP, Multicast, Address group
    author: bharath.g-m
    """

    def init(self):
        self.traffic_src_sess = self.tgs[2]['tgsess']
        self.traffic_dst_sess = self.tgs[3]['tgsess']
        self.multicast_address_group = self.drive_data['multicast_address_group']
        self.mcast_nw = self.drive_data['mcast_nw']
        self.mcast_group = self.drive_data['mcast_group'][0]

    def verify_flows(self, flow_expected='yes'):
        self.step.genStep("Verify flow details on %s" % self.sps[0]['name'])
        self.flow_count = 1
        try:
            if (flow_expected == 'yes'):
                assert_true(
                    self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[0], port=5001,
                                          multiple_details=True, expected_flow_details=self.expected_flow_details_ecva))
                assert_true(
                    self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.mcast_group, sp=self.sps[2], port=5001,
                                          multiple_details=True, expected_flow_details=self.expected_flow_details_ecvc))
            else:
                assert_false(
                    self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[0], port=5001,
                                          multiple_details=True, expected_flow_details=self.expected_flow_details_ecva))
                assert_false(
                    self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.mcast_group, sp=self.sps[2], port=5001,
                                          multiple_details=True, expected_flow_details=self.expected_flow_details_ecvc))
        except Exception as e:
            logging.info("error is %s" % e)
        self.step.genStep("Verify flow details on %s" % self.sps[1]['name'])
        self.flow_count = 2
        self.flow_index = 0
        if not self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                     multiple_details=True, expected_flow_details=self.expected_flow_details_ecvb_1):
            self.flow_index = 1
            if (flow_expected == 'yes'):
                assert_true(
                    self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                          multiple_details=True,
                                          expected_flow_details=self.expected_flow_details_ecvb_1))
            else:
                assert_false(
                    self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                          multiple_details=True,
                                          expected_flow_details=self.expected_flow_details_ecvb_1))
            self.flow_index = 0
            if (flow_expected == 'yes'):
                assert_true(
                    self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                          multiple_details=True,
                                          expected_flow_details=self.expected_flow_details_ecvb_2))
            else:
                assert_false(
                    self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                          multiple_details=True,
                                          expected_flow_details=self.expected_flow_details_ecvb_2))
        else:
            self.flow_index = 1
            if (flow_expected == 'yes'):
                assert_true(
                    self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                          multiple_details=True,
                                          expected_flow_details=self.expected_flow_details_ecvb_2))
            else:
                assert_false(
                    self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[1], port=5001,
                                          multiple_details=True,
                                          expected_flow_details=self.expected_flow_details_ecvb_2))

    def test_13_multicast_group_filtering_with_address_group_multiple_clients(self):
        self.address_group(name=self.multicast_address_group[1], change="addition", includedIPs_list=[self.mcast_nw[1]],
                           excludedIPs_list=[""], includedGroups_list=[""])
        self.address_group(name=self.multicast_address_group[0], change="addition", includedIPs_list=[self.mcast_nw[0],
                                                                                                      self.mcast_nw[4]],
                           excludedIPs_list=[""], includedGroups_list=[self.multicast_address_group[1]])

        self.step.genStep("Enable multicast and ecva-lan2-ip (%s) as rp on %s and %s" % (
        self.tb_para['ecva-lan2-ip'], self.sps[0]['name'], self.sps[1]['name']))
        self.config_multicast(sp=self.sps[0], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan2", "wan0"],
                              filter_name=self.multicast_address_group[0])
        self.config_multicast(sp=self.sps[1], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"],
                              filter_name=self.multicast_address_group[0])
        self.config_multicast(sp=self.sps[2], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"],
                              filter_name=self.multicast_address_group[0])

        # Display sh pim internal stats
        self.spsessions[0].execute("show pim internal stats")
        self.spsessions[1].execute("show pim internal stats")
        self.spsessions[0].execute("show piml adj")
        self.spsessions[1].execute("show piml adj")

        self.step.genStep("Join multicast group %s from %s" % (self.mcast_group, self.tgs[3]['name']))
        self.mcast_grp_join(self.tgs[3]['tgsess'], self.mcast_group)
        time.sleep(60)
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[0]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'}]
        self.verify_mcast_routes(self.sps[0], route_list)
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[1]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[1], route_list)

        # Display sh pim internal stats
        self.spsessions[0].execute("show pim internal stats")
        self.spsessions[1].execute("show pim internal stats")
        self.spsessions[0].execute("show piml adj")
        self.spsessions[1].execute("show piml adj")

        self.step.genStep("Start multicast stream for group %s" % self.mcast_group)
        self.send_mcast_traffic(self.tgs[2]['tgsess'], mcast_group=self.mcast_group, timeout=1000)
        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[0]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'},
                      {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2',
                       'outIntfList': 'pim1'}]
        self.verify_mcast_routes(self.sps[0], route_list)
        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[1]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'},
                      {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'pim0',
                       'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[1], route_list)

        self.send_mcast_traffic(self.tgs[4]['tgsess'], mcast_group=self.mcast_group, timeout=1000)
        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[2]['name'])
        route_list = [{'group': self.mcast_group, 'source': self.tb_para['tgc1-eth1'], 'inIntf': 'lan0',
                       'outIntfList': 'pim1'}]
        self.verify_mcast_routes(self.sps[2], route_list)

        # Display sh pim internal stats
        self.spsessions[0].execute("show pim internal stats")
        self.spsessions[1].execute("show pim internal stats")
        self.spsessions[0].execute("show piml adj")
        self.spsessions[1].execute("show piml adj")

        # Verify flow details
        self.expected_flow_details_ecva = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface',
             'value': self.interfaces[self.sps[0]['name']][2]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing',
             'value': "to_%s_%s" % (self.sps[1]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'}]
        self.expected_flow_details_ecvc = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface',
             'value': self.interfaces[self.sps[2]['name']][0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing',
             'value': "to_%s_%s" % (self.sps[1]['name'], self.BIO1)},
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
        self.flow_src_ip1 = self.tb_para['tgc1-eth1']
        self.verify_flows()
        self.step.genStep("Configure the multicast with the different Address group")
        self.config_multicast(sp=self.sps[0], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan2", "wan0"],
                              filter_name=self.multicast_address_group[1])
        self.config_multicast(sp=self.sps[1], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"],
                              filter_name=self.multicast_address_group[1])
        self.config_multicast(sp=self.sps[2], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"],
                              filter_name=self.multicast_address_group[1])
        time.sleep(300)
        self.resetFlows()
        self.step.genStep("Verify multicast routes absence on %s " % self.sps[0]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'}]
        self.verify_mcast_routes(self.sps[0], route_list, status="absence", iterations=5, interval=10)
        self.step.genStep("Verify multicast routes absence on %s " % self.sps[1]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[1], route_list, status="absence", iterations=5, interval=10)
        self.step.genStep("Verify multicast routes absence on %s " % self.sps[2]['name'])
        route_list = [{'group': self.mcast_group, 'source': self.tb_para['tgc1-eth1'], 'inIntf': 'lan0',
                       'outIntfList': 'pim1'}]
        self.verify_mcast_routes(self.sps[2], route_list, status="absence", iterations=5, interval=10)

        self.verify_flows(flow_expected='no')

        self.address_group(name=self.multicast_address_group[2], change="addition",
                           includedIPs_list=[self.mcast_nw[4], self.mcast_group],
                           excludedIPs_list=[""], includedGroups_list=[self.multicast_address_group[0],
                                                                       self.multicast_address_group[1]])
        self.step.genStep("Configure the multicast with the different Address group")
        self.config_multicast(sp=self.sps[0], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan2", "wan0"],
                              filter_name=self.multicast_address_group[2])
        self.config_multicast(sp=self.sps[1], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"],
                              filter_name=self.multicast_address_group[2])
        self.config_multicast(sp=self.sps[2], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"],
                              filter_name=self.multicast_address_group[2])
        time.sleep(60)
        self.resetFlows()
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[0]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'}]
        self.verify_mcast_routes(self.sps[0], route_list)
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[1]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[1], route_list)
        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[2]['name'])
        route_list = [{'group': self.mcast_group, 'source': self.tb_para['tgc1-eth1'], 'inIntf': 'lan0',
                       'outIntfList': 'pim1'}]
        self.verify_mcast_routes(self.sps[2], route_list)
        self.verify_flows()

    def tearDown(self):
        # Stop traffic stream on src tg and igmp join on receiver tg
        self.abortTraffic()
        self.unconfig_multicast(sp=self.sps[0], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan2", "wan0"],
                              filter_name=self.multicast_address_group[2])
        self.unconfig_multicast(sp=self.sps[1], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"],
                              filter_name=self.multicast_address_group[2])
        self.unconfig_multicast(sp=self.sps[2], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0"],
                              filter_name=self.multicast_address_group[2])
        self.address_group(name=self.multicast_address_group[1], change="delete")
        self.address_group(name=self.multicast_address_group[0], change="delete")