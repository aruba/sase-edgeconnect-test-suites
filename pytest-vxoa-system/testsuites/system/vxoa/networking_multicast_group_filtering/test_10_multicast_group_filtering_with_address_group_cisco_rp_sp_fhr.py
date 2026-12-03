import pytest
from conftest import assert_false, assert_true
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_multicast2_temp import SystemVxoaMulticast2Temp


pytestmark = [
    pytest.mark.test_multicast_group_filtering,
    pytest.mark.test_10_multicast_group_filtering_with_address_group_cisco_rp_sp_fhr
]
class Test10MulticastGroupFilteringWithAddressGroupCiscoRpSpFhr(SystemVxoaMulticast2Temp, TestCase):
    """
    VXOA-61746: Validate the multicast group filtering with stream replication to multiple sites with
    Cisco as RP and SP as FHR
    1. Configure address groups, Enable multicast routing and configure rp on VR
    2. Configure Multicast
    3. Start multicast joins
    3. check for multicast routes
    4. send multicast traffic and verify the traffic
    Features covered: Multicast group filtering, PIM, IGMP, Multicast, Address group
    author: bharath.g-m
    """

    def init(self):
        self.traffic_src_sess = self.tgs[2]['tgsess']
        self.traffic_dst_sess = self.tgs[3]['tgsess']
        self.multicast_address_group = self.drive_data['multicast_address_group']
        self.mcast_nw = self.drive_data['mcast_nw']
        self.mcast_group = self.drive_data['mcast_group'][0]

    def verify_flows(self):
        self.step.genStep("Verify flow details on %s" % self.sps[0]['name'])
        self.flow_count = 1
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip, dst_ip=self.mcast_group, sp=self.sps[0], port=5001,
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

    def test_10_multicast_group_filtering_with_address_group_cisco_rp_sp_fhr(self):
        self.address_group(name=self.multicast_address_group[1], change="addition", includedIPs_list=[self.mcast_nw[1]],
                           excludedIPs_list=[""], includedGroups_list=[""])
        self.address_group(name=self.multicast_address_group[2], change="addition", includedIPs_list=[self.mcast_nw[2]],
                           excludedIPs_list=[""], includedGroups_list=[""])
        self.address_group(name=self.multicast_address_group[0], change="addition",
                           includedIPs_list=[self.mcast_nw[0], self.mcast_nw[4]],
                           excludedIPs_list=[""],
                           includedGroups_list=[self.multicast_address_group[1], self.multicast_address_group[2]])
        self.address_group(name=self.multicast_address_group[0], change="modify", includedIPs_list=[self.mcast_nw[5]],
                           excludedIPs_list=[""], includedGroups_list=[""])

        self.step.genStep("Enable multicast routing and configure rp on %s" %self.vr_names[0])
        cmds = ["conf t", "ip multicast-routing distributed", "interface g1" "ip pim sparse-mode",
                "ip pim rp-address %s" % self.tb_para["VR1-G1"]]
        self.configure_vr(self.vrs[0]['vr_sess'], cmds)
        self.step.genStep("Enable multicast and VR1-G1 (%s) as rp on %s and %s" %
                          (self.tb_para['VR1-G1'], self.sps[0]['name'], self.sps[1]['name']))
        self.config_multicast(sp=self.sps[0], rp=self.tb_para['VR1-G1'], intf_list=["lan2", "wan0"],
                              filter_name=self.multicast_address_group[0])
        self.config_multicast(sp=self.sps[1], rp=self.tb_para['VR1-G1'], intf_list=["lan0", "wan0"],
                              filter_name=self.multicast_address_group[0])

        # Display sh pim internal stats
        self.spsessions[0].execute("show pim internal stats")
        self.spsessions[1].execute("show pim internal stats")
        self.spsessions[0].execute("show piml adj")
        self.spsessions[1].execute("show piml adj")

        self.step.genStep("Join multicast group %s from %s" % (self.mcast_group, self.tgs[3]['name']))
        self.mcast_grp_join(self.tgs[3]['tgsess'], self.mcast_group)
        time.sleep(60)

        #self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[0]['name'])
        # TBA: Currently (*, G) entry is not seen on FHR ECVA, Bulli will confirm about it
        #route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'}]
        #self.verify_mcast_routes(self.sps[0], route_list)
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[1]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[1], route_list)

        # Display sh pim internal stats
        self.spsessions[0].execute("show pim internal stats")
        self.spsessions[1].execute("show pim internal stats")
        self.spsessions[0].execute("show piml adj")
        self.spsessions[1].execute("show piml adj")

        self.step.genStep("Start multicast stream for group %s" % self.mcast_group)
        self.send_mcast_traffic(self.tgs[2]['tgsess'], mcast_group=self.mcast_group, timeout=10)
        time.sleep(60)
        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[0]['name'])
        """
        # TBA: Currently (*, G) entry is not seen on FHR ECVA, Bulli will confirm about it
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'},
                     {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2', 
                     'outIntfList': 'pim1'}]
        """
        route_list =[{'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2',
                      'outIntfList': 'pim1'}]
        self.verify_mcast_routes(self.sps[0], route_list)
        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[1]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'},
                     {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'] , 'inIntf': 'pim0',
                      'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[1], route_list)

        # Display sh pim internal stats
        self.spsessions[0].execute("show pim internal stats")
        self.spsessions[1].execute("show pim internal stats")
        self.spsessions[0].execute("show piml adj")
        self.spsessions[1].execute("show piml adj")

        # TBA: write method for parsing sh piml adjacency and verify on ecva and ecvb

        # Verify flow details
        self.step.genStep("Verify flow details on %s" % self.sps[0]['name'])
        self.expected_flow_details_ecva = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface',
             'value': self.interfaces[self.sps[0]['name']][2]},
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
        self.verify_flows()

    def tearDown(self):
        # Stop traffic stream on src tg and igmp join on receiver tg
        self.abortTraffic()
        self.unconfig_multicast(sp=self.sps[0], rp=self.tb_para['tga3-eth1'], intf_list=["lan2", "wan0"],
                                filter_name=self.multicast_address_group[0])
        self.unconfig_multicast(sp=self.sps[1], rp=self.tb_para['tga3-eth1'], intf_list=["lan0", "wan0"],
                                filter_name=self.multicast_address_group[0])
        self.address_group(name=self.multicast_address_group[2], change="delete")
        self.address_group(name=self.multicast_address_group[1], change="delete")
        self.address_group(name=self.multicast_address_group[0], change="delete")
