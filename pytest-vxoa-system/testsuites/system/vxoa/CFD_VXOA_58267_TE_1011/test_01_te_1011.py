import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *


pytestmark = [
    pytest.mark.test_te_1011,
    pytest.mark.test_01_te_1011
]
class Test01Te1011(SystemVxoaTe1011Temp, TestCase):
    """
    Features covered:
    author: bharath.g-m
    """

    def init(self):
        self.tCli = TunnelsCli()
        self.priority_in_map = [20001, 'default']
        self.exp_tn = ['to_autovrfhp-ecvb_Catchall', 'None', 'pass-through-unshaped (%s,%s)'%(self.tb_para['tga2-eth1'],self.appA_lan_ifaces[1])]

    def test_01_te_1011(self):
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=self.exp_tunnel_count, loops=30, interval=10,
                                       passthroughinclude=False)
        # erase network memory
        self.systemNetworkMemoryErase()
        self.step.genStep('Stop all sending flows')
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])
        self.flowReset()
        self.step.genStep('Sleep 30 seconds')
        time.sleep(30)

        # test icmp
        self.step.genStep('Send traffic with ping')
        logger.info("Executing : ping %s > /dev/null &" % self.tb_para['tgb1-eth1'])
        self.tgs[0]['tgsess'].execute("ping %s > /dev/null &" % self.tb_para['tgb1-eth1'])
        self.waitAndVerifyFlows(sp=0, ps=0, exp_tn=self.exp_tn[0], wan_routing=self.exp_tn[0], sec_action='Allow',
                                  priority_in_map=self.priority_in_map[0], expected=self.exp_flows[1],
                                  overlay=self.BIO1)
        self.wanem_session.execute("ifconfig %s down" % self.wanem_ifaces[1])
        self.step.genStep('Sleep 30 seconds')
        time.sleep(30)
        self.flowReset()
        self.step.genStep('Sleep 30 seconds')
        time.sleep(30)
        self.waitAndVerifyFlows(sp=0, ps=0, exp_tn=self.exp_tn[1], wan_routing=self.exp_tn[2], sec_action='Allow',
                                priority_in_map=self.priority_in_map[0], expected=self.exp_flows[1],
                                overlay=self.BIO1)
        self.wanem_session.execute("ifconfig %s up" % self.wanem_ifaces[1])
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=self.exp_tunnel_count, loops=30, interval=10,
                                       passthroughinclude=False)
        self.step.genStep('Sleep 30 seconds')
        time.sleep(30)
        self.flowReset()
        self.step.genStep('Sleep 30 seconds')
        time.sleep(30)
        self.waitAndVerifyFlows(sp=0, ps=0, exp_tn=self.exp_tn[0], wan_routing=self.exp_tn[0], sec_action='Allow',
                                  priority_in_map=self.priority_in_map[0], expected=self.exp_flows[1],
                                  overlay=self.BIO1)
        self.wanem_session.execute("ifconfig %s down" % self.wanem_ifaces[1])
        time.sleep(30)
        self.flowReset()
        self.step.genStep('Sleep 300 seconds')
        time.sleep(300)
        self.waitAndVerifyFlows(sp=0, ps=0, exp_tn=self.exp_tn[1], wan_routing=self.exp_tn[2], sec_action='Allow',
                                priority_in_map=self.priority_in_map[0], expected=self.exp_flows[1],
                                overlay=self.BIO1)
        self.wanem_session.execute("ifconfig %s up" % self.wanem_ifaces[1])
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=self.exp_tunnel_count, loops=30, interval=10,
                                       passthroughinclude=False)
        self.step.genStep('Sleep 30 seconds')
        time.sleep(30)
        self.flowReset()
        self.step.genStep('Sleep 30 seconds')
        time.sleep(30)
        self.waitAndVerifyFlows(sp=0, ps=0, exp_tn=self.exp_tn[0], wan_routing=self.exp_tn[0], sec_action='Allow',
                                  priority_in_map=self.priority_in_map[0], expected=self.exp_flows[1],
                                  overlay=self.BIO1)
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])
        self.flowReset()
        self.step.genStep('Sleep 15 seconds')
        time.sleep(15)

    def tearDown(self):
        # Stop traffic stream on src tg and igmp join on receiver tg
        self.step.genStep('Stop all sending flows')
        pingAbort(self.tgs[0])
        pingAbort(self.tgs[1])
        self.flowReset()
        self.wanem_session.execute("ifconfig %s up" % self.wanem_ifaces[1])
        self.step.genStep('Sleep 60 seconds')
        time.sleep(60)
