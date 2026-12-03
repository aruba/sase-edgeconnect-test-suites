import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_underlay,
    pytest.mark.underlay_tunnel_bandwidth,
    pytest.mark.TestWan0IntroduceLatency
]
class TestWan0IntroduceLatency(SystemVxoaUnderlayTunnelBandwidth, FlowsHelpers, TestCase):
    """
    vxoa-4589:Introduce some latency on wanem and verify outbound WAN rate
    author: ytan
    """
    def init(self):
        self.traffic_verify = {"tx": self.spsessions[1], "rx": self.spsessions[0]}
        self.sys_max_bw = 4000
        self.max_bw = 1  # unit: Mbits
        self.max_bw_configurations = [[5000, 6000, 7000, 8000], [1000, 2000, 3000, 4000]]  # [sp1_1st out bw, sp1_1st in bw, sp1_2nd out bw, sp1_2nd in bw],[ sp2_1st ...
        self.duration = 2  # 3 minutes
        self.deviation = 0.2
        self.tunnel_ip_pairs = [[(lab_credentials.get('ip_1077')), (lab_credentials.get('ip_1080'))], [(lab_credentials.get('ip_1081')), (lab_credentials.get('ip_1083'))]]
        self.tunnel_mode = "udp"
        # TGs, server, client
        self.tgs_name = ['autoul-tga1', 'autoul-tgb1']
        self.use_tunnel = 1
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.wanemsessions = [createWanemCliSession(0)]

        #self.loss[0] is for wanem0, self.loss[1] is for wanem1,
        #self.loss[0][0] is for wanem0 eth1, self.loss[0][1] is for wanem0 eth2,
        #self.loss[1][0] is for wanem1 eth1, self.loss[1][1] is for wanem1 eth2,
        self.wanem_latency = 20
        loss_str = "0 0 %d 0" % self.wanem_latency
        self.loss = [[loss_str, ""],
                     ["", ""]
                    ]

    def before(self):
        pass

    def test_Wan0IntroduceLatency(self):
        self.step.genStep("Test 1: Enable Inbound Shaper")
        self.disableDRC()
        self.enableShaper()
        self.systemVxoaUnderlayTunnelBandwidth()

        self.step.genStep("Test 2: Disable Inbound Shaper")
        self.disableShaper()
        self.systemVxoaUnderlayTunnelBandwidth()


