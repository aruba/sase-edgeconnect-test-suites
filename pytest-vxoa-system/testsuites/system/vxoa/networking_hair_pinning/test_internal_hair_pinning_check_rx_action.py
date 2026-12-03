import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.networking_hair_pinning,
    pytest.mark.hairpin_sk,
    pytest.mark.test_internal_hair_pinning_check_rx_action
]
class TestInternalHairPinningCheckRxAction(SystemVxoaHairPinningTemp, TestCase):
    """
    VXOA-50836: Check Rx Action should be None when traffic is hairpinned internally and there is no return traffic
    appliance: 8.2+
    author: Roxanne
    """

    def init(self):
        # VXs
        self.sp_name = ['sk-vxa1', 'sk-vxb1', 'sk-vxc1']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # TGs
        self.tgs_name = ['sk-tgb4', 'sk-tga1']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        # vxa wan0
        self.spa_wan0 = self.tb_para['vxa1-wan0-ip']
        # vxa lan0
        self.spa_lan0 = self.tb_para['vxa1-lan0-ip']
        # vxb bvi0
        self.spb_bvi0 = self.tb_para['vxb1-bvi0-ip']
        # vxc wan0
        self.spc_wan0 = self.tb_para['vxc1-wan0-ip']
        # tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['a2c', self.spa_wan0, self.spc_wan0, 0],
            ['b2c', self.spb_bvi0, self.spc_wan0, 1],
            ['c2a', self.spc_wan0, self.spa_wan0, 2],
            ['c2b', self.spc_wan0, self.spb_bvi0, 2]
        ]
        # tunnels count
        self.tunnels_count = [1,1,2]
        # default port testing
        self.ports = [['0'],['2153'],['5001']]
        # expected flow go through tunnel
        self.exp_flows = 2
        # sometime outbound tunnel is 'None' for iperf return
        self.exp_tn = ['c2b', 'c2a', 'None']
        self.dest = (lab_credentials.get('ip_1059'))

    def test_internal_hair_pinning_check_rx_action(self):
        # Config subnet and nexthop
        self.step.genStep("Add subnet for tg")
        src_tg_subnet = re.findall(r'.*\.', self.tb_para["tgb4-eth1"])[0] + '0/24'
        self.spsessions[1].execute('subnet %s nexthop %s' % (src_tg_subnet, self.tb_para['VR11-G1']))
        dst_tg_subnet = self.dest + '/32'
        self.spsessions[0].execute('subnet %s nexthop %s' % (dst_tg_subnet, self.tb_para['VR1-G2']))
        # set vxc as hub appliance
        self.setHubAppliance(2)
        # enable subnet sharing
        self.configSubnetSharing('enable')
        # route policies auto optimized
        self.removeExistRoutePolicies()
        # config tunnels
        self.configTunnels()
        # erase network memory
        self.systemNetworkMemoryErase()
        # send and verify flow
        self.__sendAndVerifyFlow()

    def __sendAndVerifyFlow(self):
        self.step.genStep('Stop all sending flows')
        pingAbort(self.tgs[0])

        self.step.genStep('Send traffic with ping')
        self.tgs[0]['tgsess'].execute("ping %s > /dev/null &" % self.dest)
        self.__waitAndVerifyFlows(2, 0)
        pingAbort(self.tgs[0])

    def __waitAndVerifyFlows(self, sp=0, ps=0, wait_time=60):
        self.step.genInfo('Sleep %d seconds for flow status to be changed from nexthop_ to tunnel' % wait_time)
        time.sleep(wait_time)
        self.step.genStep('Check and verify flows on %s' % self.sp_name[sp])
        ret = self.flowscli.verifyFlowsCount(spsession=self.spsessions[sp],
                                             expected=self.exp_flows,
                                             ports=self.ports[ps],
                                             src_ip=self.tgs[0]['datapath_ip'],
                                             dst_ip=self.dest
                                             )
        assert_true(ret)
        assert_true(self.flowscli.flows['Flows'][0]['tunnel'] in self.exp_tn)
        assert_true(self.flowscli.flows['Flows'][1]['tunnel'] in self.exp_tn)

        act_details = self.getFlowDetailRest(self.tgs[0]['datapath_ip'], self.dest, '0', self.sps[sp], self.exp_tn[1])
        act_details_general = act_details['General']

        expected_rx_action = "None"
        actual_rx_action = act_details_general['Route']['Rx Action']
        self.step.genInfo("Expected Rx Action:%s, Actual Rx Action: %s" % (expected_rx_action, actual_rx_action))

        expected_lan_routing = "HAIRPIN2"
        actual_lan_routing = act_details_general['Route']['LAN routing']
        self.step.genInfo("Expected LAN Routing:%s, Actual LAN routing: %s" % (expected_lan_routing, actual_lan_routing))

        assert_equal(expected_rx_action, actual_rx_action)
        assert_equal(expected_lan_routing, actual_lan_routing)

    def getFlowDetailRest(self, src_ip, dst_ip, port, sp, outbound_tunnel):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        :param src_ip:
        :param dst_ip:
        :param port:
        :param sp:
        :return:
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo(flows)
        flow = [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]]) and outbound_tunnel == str(x[29])][0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def tearDown(self):
        try:
            self.step.genStep('Stop flow')
            pingAbort(self.tgs[0])

            self.step.genStep(('Remove subnet 0.0.0.0/0 from all appliances.'))
            self.setHubAppliance(-1)

            self.step.genStep('Clear all tg information.')
            clearAllTgInfos(self.tgs)

            self.step.genStep("Reset tunnels.")
            resetTunnel(self.spsessions, self.sps)

            self.step.genStep('Close all sessions.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)