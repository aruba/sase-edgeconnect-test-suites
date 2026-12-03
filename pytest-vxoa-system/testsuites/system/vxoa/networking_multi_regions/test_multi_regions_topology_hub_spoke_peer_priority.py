import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.cli.flowscli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_regions,
    pytest.mark.networking_multi_regions,
    pytest.mark.test_multi_regions_topology_hub_spoke_peer_priority
]
class TestMultiRegionsTopologyHubSpokePeerPriority(SystemVxoaMultiRegionsTemp, TestCase):
    """
    VXOA-53077: Test Multi Regions Subnet Sharing with topology Hub & Spoke Peer Priority

    author: yizhang
    """

    def init(self):
        self.ol = self.ol_hub_spoke
        self.a3_spoke2_ips = [self.static_routes[2]]
        self.tg_names = ['tgc4', 'tga4']
        self.sp_names = ['a3', 'a1', 'c3']
        self.flowcli = FlowsCli()
        self.ecva1_hub1_peer_priority = 75
        self.ecva2_hub2_peer_priority = 125
        self.ecvc1_hub1_peer_priority = 145

    def test_multi_regions_topology_hub_spoke_peer_priority(self):
        self.a3_spoke2_routes = self.formatRoutes(self.a3_spoke2_ips)
        self.step.genStep("Apply overlay with global topology hub & spoke.")
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.applyOverlay()

        self.step.genStep("Configure peer priority on Region-C-Spoke2 for Region-A-Hub1, Region-A-Hub2, Region-C-Hub1.")
        appliancePostByIndex(RestURL.PEER_PRIORITY, {self.ecva1_name: self.ecva1_hub1_peer_priority,
                                                     self.ecva2_name: self.ecva2_hub2_peer_priority,
                                                     self.ecvc1_name: self.ecvc1_hub1_peer_priority}, 'c3')
        self.step.genStep("Sleep 180 seconds.")
        time.sleep(180)

        self.verifyRoutes(self.ecvc3_nepk, self.a3_spoke2_routes,
                          [[{'metric': 100, 'peername': self.ecva1_name, 'peerPriority': self.ecva1_hub1_peer_priority}],
                           [{'metric': 100, 'peername': self.ecva2_name, 'peerPriority': self.ecva2_hub2_peer_priority}],
                           [{'metric': 100, 'peername': self.ecvc1_name, 'peerPriority': self.ecvc1_hub1_peer_priority}]], num=3)

        self.step.genStep("Send ping traffic from tga4 to tgc4.")
        pinging(self.tgs[0], self.tgs[1])

        self.step.genStep("Verify flow is sending through this path tga4 -> ecva3 -> ecva1 -> ecvc3 -> tgc4.")
        assert_true(self.flowcli.verifyFlowsCount(self.spsessions[0], expected=1, ports=['0'],
                                                  src_ip=self.tgs[0]['datapath_ip'], dst_ip=self.tgs[1]['datapath_ip']))
        assert_true(self.flowcli.verifyFlowsCount(self.spsessions[1], expected=2, ports=['0'],
                                                  src_ip=self.tgs[0]['datapath_ip'], dst_ip=self.tgs[1]['datapath_ip']))
        assert_true(self.flowcli.verifyFlowsCount(self.spsessions[2], expected=1, ports=['0'],
                                                  src_ip=self.tgs[0]['datapath_ip'], dst_ip=self.tgs[1]['datapath_ip']))

    def restore(self):
        pingAbort(self.tgs[0])
        self.step.genStep("Restore peer priority.")
        appliancePostByIndex(RestURL.PEER_PRIORITY, {}, 'c3')
        self.ol = None
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.applyOverlay()
