import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_underlay,
    pytest.mark.underlay_tunnel_bandwidth,
    pytest.mark.TestWan0BWTg2AsUdpServer
]
class TestWan0BWTg2AsUdpServer(SystemVxoaUnderlayTunnelBandwidth, FlowsHelpers, TestCase):
    """
    vxoa-4592:Configure tunnel on wan0 max BW and verify traffic with tg2 as udp server
    author: ytan
    """
    def init(self):
        self.traffic_verify = {"tx": self.spsessions[0], "rx": self.spsessions[1]}
        self.sys_max_bw = 4000
        self.max_bw = 2  # unit: Mbits
        self.max_bw_configurations = [[5000, 6000, 7000, 8000], [1000, 2000, 3000, 4000]]  # [sp1_1st out bw, sp1_1st in bw, sp1_2nd out bw, sp1_2nd in bw],[ sp2_1st ...
        self.duration = 2  # 3 minutes
        self.deviation = 0.2
        self.tunnel_ip_pairs = [[(lab_credentials.get('ip_1077')), (lab_credentials.get('ip_1080'))], [(lab_credentials.get('ip_1081')), (lab_credentials.get('ip_1083'))]]
        self.tunnel_mode = "udp"
        # TGs, server, client
        self.tgs_name = ['autoul-tgb1', 'autoul-tga1']
        self.use_tunnel = 1
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.wanemsessions = []

        #self.loss[0] is for wanem0, self.loss[1] is for wanem1,
        #self.loss[0][0] is for wanem0 eth1, self.loss[0][1] is for wanem0 eth2,
        #self.loss[1][0] is for wanem1 eth1, self.loss[1][1] is for wanem1 eth2,
        self.loss = [["", ""],
                     ["", ""]
                    ]

    def sendVerifyTraffic(self, server_tg, client_tg):
        self.step.genStep('Send udp traffic from TG1 to TG2 through ports %s.' % self.port)

        fName = "nohup_%s.out" % self.port[0]
        server_tg['tgsess'].execute('nohup iperf -s -p %s > %s &' % (self.port[0], fName))
        time.sleep(10)
        client_tg['tgsess'].execute('nohup iperf -c %s -t 1000 -b %d -u -M 1400 -p %s > %s &' % (server_tg['datapath_ip'], self.max_bw * 200000000, self.port[0], fName))
        abortSendTrafficsByIperf(server_tg, client_tg)
        time.sleep(5)

        server_tg['tgsess'].execute('nohup iperf -s -p %s > %s &' % (self.port[0], fName))
        time.sleep(5)
        client_tg['tgsess'].execute('nohup iperf -c %s -t 1000 -b %d -u -M 1400 -p %s > %s &' %(server_tg['datapath_ip'], self.max_bw * 200000000, self.port[0], fName))

        self.step.genStep('Wait for %d seconds.'%(self.duration*60 +20))
        time.sleep(self.duration*60 +20)

        self.verifyTunnelTraffic("tx", self.traffic_verify["tx"], [self.port])
        #self.verifyTunnelTraffic("rx", self.traffic_verify["rx"], [self.port])

        abortSendTrafficsByIperf(server_tg, client_tg)

    def test_Wan0BWTg2AsUdpServer(self):
        self.step.genStep("Test 1: Enable Inbound Shaper")
        self.disableDRC()
        self.enableShaper()
        self.systemVxoaUnderlayTunnelBandwidth()

        self.step.genStep("Test 2: Disable Inbound Shaper")
        self.disableShaper()
        self.systemVxoaUnderlayTunnelBandwidth()

    def before(self):
        pass


