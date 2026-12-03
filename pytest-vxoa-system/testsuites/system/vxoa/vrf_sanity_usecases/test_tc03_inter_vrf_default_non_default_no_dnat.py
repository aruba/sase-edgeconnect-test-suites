import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_sanity_usecases,
    pytest.mark.test_tc03_inter_vrf_default_non_default_no_dnat
]
class TestVrfInterVrfDefaultNonDefaultNoDnat(SystemVrfSanityUsecasesTemp, TestCase):
    """
    Testcase for inter vrf with Default segment one side and Non-default segment other side with No DNAT rule.
    author: srath
    """

    def init(self):
        self.interfaces = [self.apply_vrf_interface1]
        self.vrfs_sp1 = ["Default"]
        self.vrfs_sp2 = ["red"]
        self.zones = ["Default"]

    def test_tc03_inter_vrf_default_non_default_no_dnat(self):
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs_sp1, zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs_sp2, zones=self.zones)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])
        self.check_packetloss(sps=[self.sp1], no_route_wan_pt=True)

