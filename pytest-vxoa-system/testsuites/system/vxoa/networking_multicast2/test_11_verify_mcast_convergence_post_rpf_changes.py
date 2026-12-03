import pytest
from conftest import assert_false, assert_true
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_multicast2_temp import SystemVxoaMulticast2Temp


pytestmark = [
    pytest.mark.systemtest_multicast2,
    pytest.mark.test_11_verify_mcast_convergence_post_rpf_changes
]
class Test11VerifyMcastConvergencePostRpfChanges(SystemVxoaMulticast2Temp, TestCase):
    """
    Validate convergence of multicast stream post RPF changes
    VXOA-62064 Validate convergence of multicast stream post RPF changes
    author: lab_user
    """

    def init(self):
        self.traffic_src_sess = self.tgs[2]['tgsess']
        self.traffic_dst_sess = self.tgs[3]['tgsess']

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

    def test_11_verify_mcast_convergence_post_rpf_changes(self):
        #self.enable_multicast(sps=[self.sps[0], self.sps[1], self.sps[3], self.sps[4]])
        self.step.genStep("Enable multicast and ecva-lan2-ip (%s) as rp on ECVA(%s), ECVB(%s), ECVD(%s) and ECVE(%s)" %
              (self.tb_para['ecva-lan2-ip'], self.sps[0]['name'], self.sps[1]['name'], self.sps[3]['name'], self.sps[4]['name']))
        self.config_multicast(sp=self.sps[0], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan2", "wan0", "wan1"])
        self.config_multicast(sp=self.sps[1], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0", "wan1"])
        self.config_multicast(sp=self.sps[3], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0", "wan1"])
        self.config_multicast(sp=self.sps[4], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0", "wan1"])

        self.step.genStep("Advertise local subnets with higher metric from ECVE, so that ECVD is preferred")
        self.enableSubnetSharing(sps=[self.sps[3]], add_local_metric=0)
        self.enableSubnetSharing(sps=[self.sps[4]], add_local_metric=15)
        time.sleep(30)
        self.step.genStep("Join multicast group %s from TGB1(%s)" % (self.mcast_group, self.tgs[3]['name']))
        self.mcast_grp_join(self.tgs[3]['tgsess'], self.mcast_group)
        time.sleep(60)
        self.step.genStep("Verify multicast routes on ECVB(%s) before starting multicast stream" % self.sps[1]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[1], route_list)
        self.step.genStep("Verify multicast routes on ECVA(%s) before starting multicast stream" % self.sps[0]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'}]
        self.verify_mcast_routes(self.sps[0], route_list)

        self.step.genStep("Start multicast stream for group %s" % self.mcast_group)
        self.send_mcast_traffic(self.tgs[5]['tgsess'], mcast_group=self.mcast_group, timeout=10)
        self.flow_src_ip = self.tb_para['tgd1-eth1']
        self.step.genStep("Verify multicast routes on ECVA(%s) after starting multicast stream" % self.sps[0]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'}]
        self.verify_mcast_routes(self.sps[0], route_list)
        self.step.genStep("Verify multicast routes on ECVB(%s) after starting multicast stream" % self.sps[1]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'},
                     {'group': self.mcast_group, 'source': self.tb_para['tgd1-eth1'], 'inIntf': 'pim2', 'outIntfList': 'lan0'}]
        self.verify_mcast_routes(self.sps[1], route_list)
        self.step.genStep("Verify multicast routes on ECVD(%s) after starting multicast stream" % self.sps[3]['name'])
        # Below route will be present initially, but disappears after sometime, hence removed from expected route list
        # {'group': self.mcast_group, 'source': self.tb_para['tgd1-eth1'], 'inIntf': 'lan0', 'outIntfList': 'pimR'}
        route_list = [{'group': self.mcast_group, 'source': self.tb_para['tgd1-eth1'], 'inIntf': 'lan0', 'outIntfList': 'pim1'}]
        self.verify_mcast_routes(self.sps[3], route_list)
        expected_flow_details_ecva_1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "to_%s_%s" % (self.sps[3]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'}]
        # Didn't include Ingress interface below because it keeps changing b/w wna0 and wan1
        expected_flow_details_ecva_2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "to_%s_%s" % (self.sps[1]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'}]
        # Check in ended flows because switchover happens and ECVD directly sends to ECVB
        self.flow_count = 2
        self.verify_flows(self.sps[0], 2, [expected_flow_details_ecva_1, expected_flow_details_ecva_2], ended_flow=True)
        # Flow on ECVB which is put on lan/egress
        expected_flow_details_ecvb_1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "to_%s_%s" % (self.sps[3]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': "MULTICAST PIM"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Implicit Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': 'Default (0)'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': 'Default (0)'}]
        # Flow on ECVB which is consumed
        expected_flow_details_ecvb_2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "to_%s_%s" % (self.sps[3]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'}]
        # Even though only two flows are expected, there are 4 flows - 2 duplicate entries
        # Will confirm the behavior during end-to-end traffic verification
        self.verify_flows(self.sps[1], 4, [expected_flow_details_ecvb_1, expected_flow_details_ecvb_2])
        expected_flow_details_ecvd_1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': self.interfaces[self.sps[3]['name']][0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "to_%s_%s" % (self.sps[0]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'}]
        expected_flow_details_ecvd_2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': self.interfaces[self.sps[3]['name']][0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "to_%s_%s" % (self.sps[1]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'}]
        self.flow_count = 1
        self.verify_flows(self.sps[3], 2, [expected_flow_details_ecvd_1], ended_flow=True)
        self.verify_flows(self.sps[3], 2, [expected_flow_details_ecvd_2])
        # Change RPF
        self.step.genStep("Make RPF Change: Advertise local subnets with higher metric from ECVD, so that ECVE is preferred")
        self.enableSubnetSharing(sps=[self.sps[3]], add_local_metric=30)
        logging.info("Wait for 30 seconds")
        time.sleep(30)
        self.step.genStep("Verify multicast routes on ECVE(%s)" % self.sps[4]['name'])
        route_list = [{'group': self.mcast_group, 'source': self.tb_para['tgd1-eth1'], 'inIntf': 'lan0', 'outIntfList': 'pim1'}]
        self.verify_mcast_routes(self.sps[4], route_list)
        expected_flow_details_ecve_1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': self.interfaces[self.sps[4]['name']][0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'Bonded Tunnel'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "to_%s_%s" % (self.sps[1]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'}]
        self.verify_flows(self.sps[4], 1, [expected_flow_details_ecve_1])
        expected_flow_details_ecvb_1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "to_%s_%s" % (self.sps[4]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': "MULTICAST PIM"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Implicit Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': 'Default (0)'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': 'Default (0)'}]
        # Flow on ECVB which is consumed
        expected_flow_details_ecvb_2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "to_%s_%s" % (self.sps[4]['name'], self.BIO1)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': ""},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'}]
        # Even though only two flows are expected, there are 4 flows - 2 duplicate entries
        # Will confirm the behavior during end-to-end traffic verification
        self.verify_flows(self.sps[1], 4, [expected_flow_details_ecvb_1, expected_flow_details_ecvb_2])

    def tearDown(self):
        # Stop traffic stream on src tg and igmp join on receiver tg
        self.abortTraffic()
        self.unconfig_multicast(sp=self.sps[0], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan2", "wan0", "wan1"])
        self.unconfig_multicast(sp=self.sps[1], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0", "wan1"])
        self.unconfig_multicast(sp=self.sps[3], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0", "wan1"])
        self.unconfig_multicast(sp=self.sps[4], rp=self.tb_para['ecva-lan2-ip'], intf_list=["lan0", "wan0", "wan1"])
        #self.enable_multicast(sps=[self.sps[0], self.sps[1], self.sps[3], self.sps[4]], enable=False)
        self.enableSubnetSharing(sps=[self.sps[3], self.sps[4]], add_local_metric=0)


