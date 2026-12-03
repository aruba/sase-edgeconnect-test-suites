import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_regions,
    pytest.mark.networking_multi_regions,
    pytest.mark.test_multi_regions_tg_connectivity_without_default_routes
]
class TestMultiRegionsTgConnectivityWithoutDefaultRoutes(SystemVxoaMultiRegionsTemp, TestCase):
    """
    VXOA-52823: Multi-Region11: Verification of connectivity between spokes in each region without configuring 0.0.0.0/0 route in hub

    author: yizhang
    """
    def init(self):
        self.sp_names = ['c3', 'a3']
        self.tg_names = ['tgc5', 'tga4']

    def test_multi_regions_tg_connectivity_without_default_routes(self):
        self.step.genStep("Send ICMP traffic from tgc5 to tga4, TGs connected to Region-C-Spoke2 and Region-A-Spoke2.")
        response = self.tgs[0]['tgsess'].execute("ping -c 5 %s" % self.tgs[1]['datapath_ip'])
        self.step.genInfo("Sleep 2 seconds.")
        time.sleep(2)
        self.step.genInfo("Response: %s." % response)
        self.step.genStep("Verify TGS connected to Spokes in different region should have reachability without "
                          "configuring any default route on Hub.")
        assert_true("5 packets transmitted, 5 received, 0% packet loss" in response)
