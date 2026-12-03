import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_regions,
    pytest.mark.networking_multi_regions,
    pytest.mark.test_multi_regions_aa_setup
]
class TestMultiRegionsSetup(SystemVxoaMultiRegionsTemp, TestCase):
    """
    Setup for Multi-Regions Subnet Sharing Test Cases.

    author: yizhang
    """

    def init(self):
        # Default topology for testing: Regional Hub & Spoke
        self.tunnels_up_count = [3, 3, 2, 4, 1, 1]
        self.bgp_peer = [self.tb_params['VR1-eth1'], self.tb_params['VR4-eth1']]
        self.bgp_router = [self.tb_params['ecva3-lan1-ip'], self.tb_params['ecvc3-lan1-ip']]
        self.bgp_asn = ['100', '300']
        self.bgp_remote_asn = ['101', '301']
        self.sp_names = ['a1', 'a2', 'a3', 'c1', 'c2', 'c3']
        self.nexthop_ips = [self.tb_params['wanem1-eth1'],self.tb_params['wanem1-eth2'],self.tb_params['wanem1-eth3'],self.tb_params['wanem1-eth6'],self.tb_params['wanem1-eth7'],self.tb_params['wanem1-eth8']]
        self.bgp_vr_a3=['router bgp 101', 'bgp log-neighbor-changes', 'redistribute connected', 'redistribute static', 'neighbor {} remote-as 100'.format(self.bgp_router[0]), 'exit', 'exit']
        self.bgp_vr_c3=['router bgp 301', 'bgp log-neighbor-changes', 'redistribute connected', 'redistribute static', 'neighbor {} remote-as 300'.format(self.bgp_router[1]), 'exit', 'exit']

    def test_multi_regions_setup(self):
        self.addLabels()
        self.enableRegionalRouting()
        self.allowBGPRedistribute()
        self.enableSunetSharing()
        self.unassignRegions()
        self.removeRegions()
        self.addRegions()
        self.assignRegions()

        self.gms_rest.removeApplyOverlay()
        time.sleep(60)
        self.configureHubs()
        self.removeOverlayMrss()
        self.applyOverlay()

        self.verifyTunnelsUp()
        self.delStaticRoutes()
        self.addStaticRoutes()
        self.configureEBGP()
