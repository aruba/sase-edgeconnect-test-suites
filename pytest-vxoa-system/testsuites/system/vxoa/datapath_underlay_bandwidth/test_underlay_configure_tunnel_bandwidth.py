import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_underlay,
    pytest.mark.underlay_tunnel_bandwidth,
    pytest.mark.TestConfigureTunnelVerifyTunnelBW
]
class TestConfigureTunnelVerifyTunnelBW(SystemVxoaUnderlayTunnelBandwidth, FlowsHelpers, TestCase):
    """
    vxoa-4570:Configure tunnel on wan0/wan1 max BW and verify tunnel configured
    author: ytan
    """
    def init(self):
        self.traffic_verify = {"tx": self.spsessions[1], "rx": self.spsessions[0]}
        self.sys_max_bw = 4000
        self.max_bw = 1  # unit: Mbits
        self.max_bw_configurations = [[5000, 6000, 7000, 8000], [1000, 2000, 3000, 4000]]  # [sp1_1st out bw, sp1_1st in bw, sp1_2nd out bw, sp1_2nd in bw],[ sp2_1st ...
        self.duration = 3  # 3 minutes
        self.deviation = 0.2
        self.tunnel_ip_pairs = [[(lab_credentials.get('ip_1077')), (lab_credentials.get('ip_1080'))], [(lab_credentials.get('ip_1081')), (lab_credentials.get('ip_1083'))]]
        self.tunnel_mode = "udp"
        # TGs, server, client
        #self.tgs_name = ['autoul-tga1', 'autoul-tgb1']
        #self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.tgs = []
        self.wanemsessions = []

        #self.loss[0] is for wanem0, self.loss[1] is for wanem1,
        #self.loss[0][0] is for wanem0 eth1, self.loss[0][1] is for wanem0 eth2,
        #self.loss[1][0] is for wanem1 eth1, self.loss[1][1] is for wanem1 eth2,
        self.loss = [["", ""],
                     ["", ""]
                    ]

    def test_ConfigureTunnelVerifyTunnelBW(self):
        self.step.genStep("Test 1: Enable Inbound Shaper")
        self.disableDRC()
        self.enableShaper()
        self.systemVxoaUnderlayTunnelBandwidth()

        self.step.genStep("Test 2: Disable Inbound Shaper")
        self.disableShaper()
        self.systemVxoaUnderlayTunnelBandwidth()

    def before(self):
        pass


