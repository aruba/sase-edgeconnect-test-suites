import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.networking_hair_pinning,
    pytest.mark.hairpin_sk,
    pytest.mark.TestInternalHairPinningServerMode
]
class TestInternalHairPinningServerMode(SystemVxoaHairPinningTemp, TestCase):
    """
    vxoa-3760:Internal Hair-pinning in Server Mode

    author: jhuang
    """

    def init(self):
        # VXs
        self.sp_name = ['sk-vxb1', 'sk-vxc1', 'sk-vxd1']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # TGs
        self.tgs_name = ['sk-tgc4', 'sk-tgb4']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        # vxb bvi0
        self.spb_bvi0 = self.tb_para['vxb1-bvi0-ip']
        # vxc wan0
        self.spc_wan0 = self.tb_para['vxc1-wan0-ip']
        # vxd mgmt0
        self.spd_mgmt0 = self.tb_para['vxd1-mgmt0-ip']
        # tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['b2d', self.spb_bvi0, self.spd_mgmt0, 0],
            ['c2d', self.spc_wan0, self.spd_mgmt0, 1],
            ['d2b', self.spd_mgmt0, self.spb_bvi0, 2],
            ['d2c', self.spd_mgmt0, self.spc_wan0, 2]
        ]
        # tunnels count
        self.tunnels_count = [1,1,2]
        # default port testing
        self.ports = [['0'],['2153'],['5001']]
        # expected flow go through tunnel
        self.exp_flows = 2
        # sometime outbound tunnel is 'None' for iperf return
        self.exp_tn = ['d2c', 'd2b', 'None']

        self.beyond821 = compareApplianceVersion(self.spsessions[0], '8.2.1')
        if self.beyond821:
            self.advertize = ""
        else:
            self.advertize = "advertize enable"

    def confgiHairPin(self, sp, sess, status='enable'):
        beyond_8173 = compareApplianceVersion(sess, (lab_credentials.get('ip_0333')))
        self.step.genInfo("beyond_8173: %s" % beyond_8173)
        if beyond_8173:
            self.step.genStep(("Hair-pin option is not available since " + lab_credentials.get('ip_0333') + "+, Internal hairpin is now ALWAYS ON."))
        else:
            self.step.genStep("Disable hair-pinning on all the other appliances")
            for num, sess in enumerate(self.spsessions):
                sess.execute("system int-hairpin disable")
                if status=='enable' and num==sp:
                    self.step.genStep("%s hair-pinning on %s" % (status, self.sp_name[sp]))
                    sess.execute("system int-hairpin %s" % status)

    def test_InternalHairPinningServerMode(self):
        # enable hair-pin on vxd
        self.confgiHairPin(2, self.spsessions[2], 'enable')
        # set vxd as hub appliance
        self.setHubAppliance(2)
        # enable subnet sharing
        self.configSubnetSharing('enable')
        # route policies auto optimized
        self.removeExistRoutePolicies()
        # Config subnet and nexthop
        if 0 < self.vxoa_version <= 816:
            # Add Lan side route on sk-vxb1 and sk-vxc1
            self.step.genStep("Add Lan side route on sk-vxb1 and sk-vxc1")
            self.spsessions[0].execute(('ip datapath route 0.0.0.0 /0 %s metric 10') % self.tb_para['VR11-G1'])
            self.spsessions[1].execute(('ip datapath route 0.0.0.0 /0 %s metric 10') % self.tb_para['VR17-G1'])
        else:
            self.step.genStep("Add subnet for tg")
            src_tg_subnet = re.findall(r'.*\.', self.tb_para["tgc4-eth1"])[0] + '0/24'
            self.spsessions[1].execute('subnet %s %s' % (src_tg_subnet, self.advertize))
            self.spsessions[1].execute('subnet %s nexthop %s' % (src_tg_subnet, self.tb_para['VR17-G1']))
            dst_tg_subnet = re.findall(r'.*\.', self.tb_para["tgb4-eth1"])[0] + '0/24'
            self.spsessions[0].execute('subnet %s %s' % (dst_tg_subnet, self.advertize))
            self.spsessions[0].execute('subnet %s nexthop %s' % (dst_tg_subnet, self.tb_para['VR11-G1']))
        # config tunnels
        self.configTunnels()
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
        self.step.genStep('Send traffic with ping')
        pinging(self.tgs[0], self.tgs[1])
        self.__waitAndVerifyFlows(2, 0)
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

        # test tcpperf
        self.step.genStep('Send traffic with tcpperf')
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ports=self.ports[1])
        self.__waitAndVerifyFlows(2, 1)
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

        # test iperf
        self.step.genStep('Send traffic with iperf')
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.ports[2])
        self.__waitAndVerifyFlows(2, 2)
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

            self.step.genStep(('Remove subnet 0.0.0.0/0 from all appliances.'))
            self.setHubAppliance(-1)

            self.step.genStep('Disable Internal hair-pinning from CLI in spa.')
            self.confgiHairPin(2, self.spsessions[2], 'disable')

            self.step.genStep('Clear all tg information.')
            clearAllTgInfos(self.tgs)

            self.step.genStep("Reset tunnels.")
            resetTunnel(self.spsessions, self.sps)

            if 0 < self.vxoa_version <= 816:
                self.step.genStep("Remove Lan side route on sk-vxb1 and sk-vxc1")
                self.spsessions[0].execute(('no ip datapath route 0.0.0.0 /0 %s') % self.tb_para['VR11-G1'])
                self.spsessions[1].execute(('no ip datapath route 0.0.0.0 /0 %s') % self.tb_para['VR17-G1'])

            self.step.genStep('Close all sessions.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)