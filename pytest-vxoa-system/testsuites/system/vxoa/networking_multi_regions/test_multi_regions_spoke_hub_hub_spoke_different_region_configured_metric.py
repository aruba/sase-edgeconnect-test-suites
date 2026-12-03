import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_regions,
    pytest.mark.networking_multi_regions,
    pytest.mark.test_multi_regions_spoke_hub_hub_spoke_different_region_configured_metric
]
class TestMultiRegionsSpokeHubHubSpokeDifferentRegionConfiguredMetric(SystemVxoaMultiRegionsTemp, TestCase):
    """
    VXOA-52397: Multi-Region5: Verification of hub has metric increased by configured value

    author: yizhang
    """
    def init(self):
        self.sp_names = ['c3']
        # ips static
        self.c3_spoke2_ips = [self.static_routes[-1]]
        self.nexthop_ips = [self.tb_params['wanem1-eth8']]

    def test_multi_regions_spoke_hub_hub_spoke_different_region_configured_metric(self):
        self.c3_spoke2_routes = self.formatRoutes(self.c3_spoke2_ips)

        self.step.genStep("Update route metric to 75, make sure that route should updated in different Regions "
                          "immediately.")
        # self.spsessions[0].execute("subnet %s metric 75" % self.c3_spoke2_routes[0])
        self.spsessions[0].execute("subnet %s nexthop %s interface wan0 metric 75" % (self.c3_spoke2_routes[0], self.nexthop_ips[0]))
        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)

        self.step.genStep("Check Region-C-Spoke2 static route on Region-C-Spoke2.")
        self.verifyRoutes(self.ecvc3_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'configured': True, 'local': True, 'metric': 75}]])

        self.step.genStep("Check route learned on Region-C-Hub1 from Region-C-Spoke2 are advertised to Hubs in other "
                          "regions.")
        self.verifyRoutes(self.ecvc1_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'learnFrom': 'LRN_SPS_SPOKE', 'peername': self.ecvc3_name, 'metric': 75,
                             'aspath': '300'}]])

        self.step.genStep("Region-C-Hub1 should advertise static route from Region-C-Spoke2 to "
                          "Region-A-Hub1 , Region-A-Hub2.")
        self.verifyRoutes(self.ecva1_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 125,
                             'aspath': '300'}]])
        self.verifyRoutes(self.ecva2_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecvc1_name, 'metric': 125,
                             'aspath': '300'}]])

        self.step.genStep("Check route learned on Region-A-Spoke2. Region-A-Spoke2 should have routes with metric ("
                          "75+50+50=175) ")
        self.verifyRoutes(self.ecva3_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecva1_name, 'metric': 175, 'aspath': '300'}],
                           [{'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecva2_name, 'metric': 175, 'aspath': '300'}]], num=2)

    def restore(self):
        self.step.genStep("Restore route metric to 50.")
        self.spsessions[0].execute("subnet %s nexthop %s interface wan0 metric 50" % (self.c3_spoke2_routes[0], self.nexthop_ips[0]))
        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)
