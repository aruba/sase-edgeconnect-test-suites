import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.networking_hair_pinning,
    pytest.mark.hairpin_sk,
    pytest.mark.test_ExternalHairPinningBridgeMode
]
class TestExternalHairPinningBridgeMode(SystemVxoaHairPinningTemp, TestCase):
    """
    vxoa-3764:External Hair-pinning in Bridge Mode

    author: jhuang
    """
    def init(self):
        # VXs
        self.sp_name = ['sk-vxa1', 'sk-vxb1', 'sk-vxc1']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs_name = ['sk-tgc4', 'sk-tga1']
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
            ['a2b', self.spa_wan0, self.spb_bvi0, 0],
            ['b2a', self.spb_bvi0, self.spa_wan0, 1],
            ['b2c', self.spb_bvi0, self.spc_wan0, 1],
            ['c2b', self.spc_wan0, self.spb_bvi0, 2]
        ]
        # tunnels count
        self.tunnels_count = [1, 2, 1]
        # default port testing
        self.ports = [['0'], ['2153'], ['5001']]
        # expected flow go through tunnel
        self.exp_flows = 2
        # sometime outbound tunnel is 'None' for iperf return
        self.exp_tn = ['b2c', 'b2a', 'None']
        # tgs datapath ip
        self.dp_ip = [self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']]
        # sk-VR11 G1
        self.ex_ip_out = self.tb_para['VR11-G1']
        # SK-vxb1 bvi0
        self.ex_ip_in = self.spb_bvi0

        self.beyond821 = compareApplianceVersion(self.spsessions[0], '8.2.1')
        if self.beyond821:
            self.advertize = ""
        else:
            self.advertize = "advertize enable"

    def __configExternalRoute(self, sp):
        if 0 < self.vxoa_version <= 816:
            self.step.genStep(("add route to sk-vxb1 bvi0: ip datapath route 0.0.0.0 /0 %s metric 10") % self.ex_ip_out)
            self.spsessions[sp].execute(('ip datapath route 0.0.0.0 /0 %s metric 10') % self.ex_ip_out)
            self.step.genStep(("add route to sk-VR11(hair-pin back to bvi0): 0.0.0.0/0 via %s") % self.ex_ip_in)
            # check sk-VR11 should see an ip route: 0.0.0.0/0 via <redacted-ip>
        else:
            self.spsessions[sp].execute(('subnet 0.0.0.0/0 nexthop %s') % self.ex_ip_out)
            self.spsessions[sp].execute(('subnet 0.0.0.0/0 nexthop %s metric 10') % self.ex_ip_out)
            self.spsessions[sp].execute(('subnet 0.0.0.0/0 nexthop %s %s') % (self.ex_ip_out, self.advertize))
            self.spsessions[sp].execute(('subnet 0.0.0.0/0 nexthop %s dir from-wan') % self.ex_ip_out)

    def test_ExternalHairPinningBridgeMode(self):
        self.step.genStep(("Hair-pin option is not available since " + lab_credentials.get('ip_0333') + "+, Internal hairpin is now ALWAYS ON."))
        # disable hair-pin
        self.confgiHairPin('disable')
        # set vxb as hub appliance
        self.setHubAppliance(1)
        # enable subnet sharing
        self.configSubnetSharing('enable')
        # route policies auto optimized
        self.removeExistRoutePolicies()
        # add route to vxb bvi0
        self.__configExternalRoute(1)
        # Config subnet and nexthop
        if 0 < self.vxoa_version <= 816:
            # Add subnet for sk-tga1
            self.step.genStep("Add subnet for sk-tga1")
            dst_tg_subnet = re.findall(r'.*\.', self.tb_para["tga1-eth1"])[0] + '0/24'
            self.spsessions[0].execute('subnet %s %s' % (dst_tg_subnet, self.advertize))
            # Add subnet for sk-tgc4
            self.step.genStep("Add subnet for sk-tgc4")
            dst_tg_subnet = re.findall(r'.*\.', self.tb_para["tgc4-eth1"])[0] + '0/24'
            self.spsessions[2].execute('subnet %s %s' % (dst_tg_subnet,self.advertize))
            # Add Lan side route on sk-vxc1 for sk-tgc4
            self.step.genStep("Add Lan side route on sk-vxc1 for sk-tgc4")
            dst_tg_dp = re.findall(r'.*\.', self.tb_para["tgc4-eth1"])[0] + '0 /24'
            self.spsessions[2].execute('ip datapath route %s %s metric 10' % (dst_tg_dp, self.tb_para['VR17-G1']))
        else:
            self.step.genStep("Add subnet for tg")
            src_tg_subnet = re.findall(r'.*\.', self.tb_para["tgc4-eth1"])[0] + '0/24'
            self.spsessions[2].execute('subnet %s %s' % (src_tg_subnet,self.advertize))
            self.spsessions[2].execute('subnet %s nexthop %s' % (src_tg_subnet, self.tb_para['VR17-G1']))
            dst_tg_subnet = re.findall(r'.*\.', self.tb_para["tga1-eth1"])[0] + '0/24'
            self.spsessions[0].execute('subnet %s %s' % (dst_tg_subnet, self.advertize))
            self.spsessions[0].execute('subnet %s nexthop %s' % (dst_tg_subnet, self.tb_para['VR1-G2']))
        # config tunnels
        self.configTunnels()
        # route policies auto optimized
        if self.vxoa_version >= 817 or self.vxoa_version==0:
            self.step.genStep('Config route policies auto optimized on %s' % self.sp_name[0])
            self.spsessions[0].execute(('route-map map1 10 match matchstr dst_ip:' + lab_credentials.get('ip_1070') + '/24'))
            self.spsessions[0].execute('route-map map1 10 set tunnel a2b if-down pass-through')
            self.spsessions[0].execute('route-map map1 10 comment ""')
            self.step.genStep('Config route policies auto optimized on %s' % self.sp_name[2])
            self.spsessions[2].execute(('route-map map1 10 match matchstr dst_ip:' + lab_credentials.get('ip_1058') + '/24'))
            self.spsessions[2].execute('route-map map1 10 set tunnel c2b if-down pass-through')
            self.spsessions[2].execute('route-map map1 10 comment ""')
        # send and verify flow
        self.__sendAndVerifyFlow()

    def __sendAndVerifyFlow(self):
        self.step.genStep('Stop all sending flows')
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        self.step.genStep('Sleep 30 seconds')
        time.sleep(30)

        # erase network memory
        self.systemNetworkMemoryErase()

        # test icmp
        self.step.genStep('Send traffic from %s to %s with ping' % (self.tgs_name[0],self.tgs_name[1]))
        pinging(self.tgs[0], self.tgs[1])
        self.__waitAndVerifyFlows(1, 0)
        self.verifyExternalHairpin(1)
        #pingAbort(self.tgs[0])
        #pingAbort(self.tgs[1])
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

        # test tcpperf
        self.step.genStep('Send traffic from %s to %s with tcpperf' % (self.tgs_name[0],self.tgs_name[1]))
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ports=self.ports[1])
        self.__waitAndVerifyFlows(1, 1)
        self.verifyExternalHairpin(1)
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

        # test iperf
        self.step.genStep('Send traffic from %s to %s with iperf' % (self.tgs_name[0],self.tgs_name[1]))
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.ports[2])
        self.__waitAndVerifyFlows(1, 2)
        self.verifyExternalHairpin(1)
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

    def __waitAndVerifyFlows(self, sp=0, ps=0, wait_time=60):
        self.step.genInfo('Sleep %d seconds for flow status to be changed from nexthop_ to tunnel' % wait_time)
        wait_time = 30 if (0 < self.vxoa_version <= 816) else wait_time
        time.sleep(wait_time)
        self.step.genStep('Check and verify flows on %s' % self.sp_name[sp])
        ret = self.flowscli.verifyFlowsCount(spsession=self.spsessions[sp],
                                             expected=self.exp_flows,
                                             ports=self.ports[ps],
                                             src_ip=self.tgs[0]['datapath_ip'],
                                             dst_ip=self.tgs[1]['datapath_ip']
                                             )
        assert_true(ret)
        assert_true(self.flowscli.flows['Flows'][0]['tunnel'] in self.exp_tn)
        assert_true(self.flowscli.flows['Flows'][1]['tunnel'] in self.exp_tn)

    def tearDown(self):
        try:
            self.step.genStep('Stop flow')
            pingAbort(self.tgs[0])
            pingAbort(self.tgs[1])
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])

            self.step.genStep('Clear all tg information.')
            clearAllTgInfos(self.tgs)

            self.step.genStep(("Remove 0.0.0.0/0 subnet"))
            self.setHubAppliance(-1)

            self.confgiHairPin('enable')

            self.removeExistRoutePolicies()

            self.step.genStep("Reset tunnels.")
            resetTunnel(self.spsessions, self.sps)

            if 0 < self.vxoa_version <= 816:
                self.step.genStep("Remove Lan side route on sk-vxb1 for sk-tgb4")
                self.spsessions[1].execute(('no ip datapath route 0.0.0.0 /0 %s') % self.ex_ip_out)
                self.step.genStep("Remove Lan side route on sk-vxc1 for sk-tgc4")
                dst_tg_dp = re.findall(r'.*\.', self.tb_para["tgc4-eth1"])[0] + '0 /24'
                self.spsessions[2].execute('no ip datapath route %s %s' % (dst_tg_dp, self.tb_para['VR17-G1']))
            else:
                self.spsessions[1].execute(('no subnet 0.0.0.0/0 nexthop %s') % self.ex_ip_out)
            time.sleep(5)

            self.step.genStep('Close all sessions.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)