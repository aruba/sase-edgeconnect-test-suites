import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_regions,
    pytest.mark.networking_multi_regions,
    pytest.mark.test_multi_regions_reboot
]
class TestMultiRegionsReboot(SystemVxoaMultiRegionsTemp, TestCase):
    """
    VXOA-52867: Multi-Region7: Verification of subnet sharing after reloading Hub/Spoke

    author: yizhang
    """

    def init(self):
        self.sp_names = ['c3', 'c1', 'a1']
        # ips local, static, BGP
        self.c3_spoke2_ips = [self.tb_params['ecvc3-lan0-ip'], self.static_routes[-1], self.tb_params['tgc5-eth1']]
        self.skip_errors = True

    def test_multi_regions_reboot(self):
        self.c3_spoke2_routes = self.formatRoutes(self.c3_spoke2_ips)

        self.verifyRoutesOnRegionASpoke2()

        # Reload Region-C-Spoke2
        self.rebootAppliance(self.sp_names[0])
        self.verifyRoutesOnRegionASpoke2()

        # Reload Region-C-Hub1
        self.rebootAppliance(self.sp_names[1])
        self.verifyRoutesOnRegionASpoke2()

        # Reload Region-A-Hub1
        self.rebootAppliance(self.sp_names[2])
        self.verifyRoutesOnRegionASpoke2()

    def rebootAppliance(self, sp_index):
        self.step.genStep("Reboot appliance %s." % sp_index)
        sess = self.spsessions[self.sp_names.index(sp_index)]
        sess.execute("write memory")
        sess.execute("reboot")
        assert_true(session.waitForAppliancesToReboot([sess], unreachableTimeout=300, rebootTimeout=300, final_wait=90))
        sess.close()

    def verifyRoutesOnRegionASpoke2(self):
        self.step.genStep("Check route learned on Region-A-Spoke2. Region-A-Spoke2 should have routes with metric ("
                          "50+50+50=150) ")
        self.verifyRoutes(self.ecva3_nepk, self.c3_spoke2_routes,
                          [[{'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecva1_name, 'metric': 150,
                             'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecva1_name, 'metric': 150,
                             'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecva1_name, 'metric': 170,
                             'aspath': '300,301', 'routeType': 'EBGP', 'learned_bgp': True}],
                           [{'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecva2_name, 'metric': 150,
                             'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecva2_name, 'metric': 150,
                             'aspath': '300'},
                            {'state': 'UP', 'learnFrom': 'LRN_SPS_HUB', 'peername': self.ecva2_name, 'metric': 170,
                             'aspath': '300,301', 'routeType': 'EBGP', 'learned_bgp': True}]], num=2)

    def tearDown(self):
        pass
