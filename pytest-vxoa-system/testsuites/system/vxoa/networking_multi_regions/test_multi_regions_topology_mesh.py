import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_regions,
    pytest.mark.networking_multi_regions,
    pytest.mark.test_multi_regions_topology_mesh
]
class TestMultiRegionsTopologyMesh(SystemVxoaMultiRegionsTemp, TestCase):
    """
    VXOA-53010: Test Multi Regions Subnet Sharing with topology Mesh

    author: yizhang
    """

    def init(self):
        self.sp_names = ['a1', 'a2', 'a3', 'c1', 'c2']
        self.ol = self.ol_mesh
        self.c3_spoke2_ips = [self.static_routes[-1]]
        self.exp_routing_peers = [[self.ecva2_name, self.ecva3_name, self.ecvc1_name, self.ecvc2_name, self.ecvc3_name],
                                  [self.ecva1_name, self.ecva3_name, self.ecvc1_name, self.ecvc2_name, self.ecvc3_name],
                                  [self.ecva1_name, self.ecva2_name, self.ecvc1_name, self.ecvc2_name, self.ecvc3_name],
                                  [self.ecva1_name, self.ecva2_name, self.ecva3_name, self.ecvc2_name, self.ecvc3_name],
                                  [self.ecva1_name, self.ecva2_name, self.ecva3_name, self.ecvc1_name, self.ecvc3_name],
                                  [self.ecva1_name, self.ecva2_name, self.ecva3_name, self.ecvc1_name, self.ecvc2_name]]

    def test_multi_regions_topology_mesh(self):
        self.c3_spoke2_routes = self.formatRoutes(self.c3_spoke2_ips)
        self.step.genStep("Apply overlay with global topology mesh.")
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        time.sleep(90)
        self.applyOverlay()
        self.step.genStep("Sleep 120 seconds.")
        time.sleep(120)
        self.verifyRoutingPeers()

        self.verifyRoutes(self.ecva1_nepk, self.c3_spoke2_routes,
                          [[{'metric': 100, 'peername': self.ecvc1_name}], [{'metric': 50, 'peername': self.ecvc3_name}]], num=2)
        self.verifyRoutes(self.ecva2_nepk, self.c3_spoke2_routes,
                          [[{'metric': 100, 'peername': self.ecvc1_name}], [{'metric': 50, 'peername': self.ecvc3_name}]], num=2)
        self.verifyRoutes(self.ecva3_nepk, self.c3_spoke2_routes,
                          [[{'metric': 50, 'peername': self.ecvc3_name}], [{'metric': 100, 'peername': self.ecva1_name}],
                           [{'metric': 100, 'peername': self.ecva2_name}], [{'metric': 100, 'peername': self.ecvc1_name}]], num=4)
        self.verifyRoutes(self.ecvc1_nepk, self.c3_spoke2_routes, [[{'metric': 50, 'peername': self.ecvc3_name}]])
        self.verifyRoutes(self.ecvc2_nepk, self.c3_spoke2_routes,
                          [[{'metric': 50, 'peername': self.ecvc3_name}], [{'metric': 100, 'peername': self.ecvc1_name}]], num=2)

    def restore(self):
        self.ol = None
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.applyOverlay()
