import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_sanity_usecases,
    pytest.mark.test_tc05_inter_vrf_non_default_non_default_dnat
]
class TestVrfInterVrfNonDefaultNonDefaultDnat(SystemVrfSanityUsecasesTemp, TestCase):
    """
    Testcase for inter vrf with Non-default segment one side and Non-default segment other side with Inter segment DNAT rule.
    author: srath
    """

    def init(self):
        self.interfaces = [self.apply_vrf_interface1]
        self.vrfs_sp1 = ["blue"]
        self.vrfs_sp2 = ["red"]
        self.zones = ["Default"]

    def test_tc05_inter_vrf_non_default_non_default_dnat(self):
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs_sp1, zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs_sp2, zones=self.zones)
        self.addIntersegment_DNAT(src_segment=self.vrfs_sp1[0], dst_segment=self.vrfs_sp2[0], dst_ip=self.dnat_dest_ip1)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])
        self.check_packetloss(sps=[self.sp1], security_policy_drop=True)

    def clear_script(self):
        try:
            self.deleteIntersegment_DNAT(self.vrfs_sp1[0])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)