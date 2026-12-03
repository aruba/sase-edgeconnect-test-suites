import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.networking_hair_pinning,
    pytest.mark.hairpin_sk,
    pytest.mark.TestInternalHairPinningInlineRouter
]
class TestInternalHairPinningInlineRouter(SystemVxoaHairPinningTemp, TestCase):
    """
    vxoa-3762:Internal Hair-pinning in Inline-Router Mode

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

    def test_InternalHairPinningInlineRouter(self):
        # enable hair-pin on vxc
        self.confgiHairPin(2, self.spsessions[2], 'enable')
        # Config subnet and nexthop
        if 0 < self.vxoa_version <= 816:
            # Add Lan side route on sk-vxb4
            self.step.genStep("Add Lan side route on sk-vxb4")
            self.spsessions[1].execute(('ip datapath route 0.0.0.0 /0 %s metric 10') % self.tb_para['VR11-G1'])
            # Remove Lan side route from sk-vxc1
            self.step.genStep("Remove Lan side route from sk-vxc1")
            self.spsessions[2].execute(('no ip datapath route 0.0.0.0 /0 %s') % self.tb_para['VR17-G1'])
        else:
            self.step.genStep("Add subnet for tg")
            src_tg_subnet = re.findall(r'.*\.', self.tb_para["tgb4-eth1"])[0] + '0/24'
            self.spsessions[1].execute('subnet %s %s' % (src_tg_subnet, self.advertize))
            self.spsessions[1].execute('subnet %s nexthop %s' % (src_tg_subnet, self.tb_para['VR11-G1']))
            dst_tg_subnet = re.findall(r'.*\.', self.tb_para["tga1-eth1"])[0] + '0/24'
            self.spsessions[0].execute('subnet %s %s' % (dst_tg_subnet, self.advertize))
            self.spsessions[0].execute('subnet %s nexthop %s' % (dst_tg_subnet, self.tb_para['VR1-G2']))
        # set vxc as hub appliance
        self.setHubAppliance(2)
        # enable subnet sharing
        self.configSubnetSharing('enable')
        # route policies auto optimized
        self.removeExistRoutePolicies()
        # config tunnels
        self.configTunnels()
        if 0 < self.vxoa_version <= 816:
            # MUST check and verify subnet learned are good otherwise send flow will NOT success
            self.step.genStep('MUST check and verify subnet learned are good otherwise send flow will NOT success')
            self.__verifySubnetLearned(2)
        # erase network memory
        self.systemNetworkMemoryErase()
        # send and verify flow
        self.__sendAndVerifyFlow()

    def __verifySubnetLearned(self, sp):
        src_tg_subnet = re.findall(r'.*\.', self.tb_para["tgb4-eth1"])[0] + '0/24'
        src_sp_subnet = 'learned from %s' % self.spb_bvi0
        dst_tg_subnet = re.findall(r'.*\.', self.tb_para["tga1-eth1"])[0] + '0/24'
        dst_sp_subnet = 'learned from %s' % self.spa_wan0
        subnet_src = 0
        subnet_dst = 0
        for i in range(1, 20):
            self.step.genStep('Loop %d Verify subnet learned on %s' % (i, self.sp_name[sp]))
            output = self.spsessions[sp].execute('show subnet learned')
            rows = output.split('\r\n')
            self.step.genInfo('rows: %s' % rows)
            for item in rows:
                row = item.strip()
                if row.startswith(src_tg_subnet) and src_sp_subnet in row:
                    self.step.genInfo('Found scr tg subnet: %s' % row)
                    subnet_src = 1
                elif row.startswith(dst_tg_subnet) and dst_sp_subnet in row:
                    self.step.genInfo('Found dst tg subnet: %s' % row)
                    subnet_dst = 1
            if subnet_src == 1 and subnet_dst == 1:
                break
            self.step.genStep('Sleep 10 seconds and try once again')
            time.sleep(15)
        assert_equal(subnet_src, 1)
        assert_equal(subnet_dst, 1)

    def __sendAndVerifyFlow(self):
        self.step.genStep('Stop all sending flows')
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        self.step.genStep('Sleep 30 seconds')
        time.sleep(30)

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
                # Remove Lan side route on sk-vxb1 for sk-tgb4
                self.step.genStep("Remove Lan side route on sk-vxb1 for sk-tgb4")
                self.spsessions[1].execute(('no ip datapath route 0.0.0.0 /0 %s') % self.tb_para['VR11-G1'])

            self.step.genStep('Close all sessions.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)