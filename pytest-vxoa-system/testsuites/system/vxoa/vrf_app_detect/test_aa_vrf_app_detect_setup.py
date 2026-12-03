import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_app_detect,
    pytest.mark.test_aa_vrf_app_detect_setup
]
class TestVrfDnsProxySetup(SystemVxoaVrfAppDetectTemp, TestCase):
    """
    VXOA-57369: Setup for vrf application detection testcases.
    author: srath
    """
    def init(self):
        self.change_interfaces = [self.change_interface[0]]
        self.changed_ips = [self.change_interface[1]]
        self.old_ips = [self.old_interface[1]]

    def test_aa_vrf_app_detect_setup(self):
        self.add_segments()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sp1) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.createBIO_vrf()
        self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])
        self.update_deployment_profile(self.sp2, all_update=False, ip_update=True, interfaces=self.change_interfaces, ips=self.changed_ips)
        self.set_tg_interface_ip(tg=self.change_TG[0], int=self.change_TG[1], ip=self.change_TG[2], mask="255.255.255.0")
        self.add_tg_route(tg=self.change_TG[0], target_network=self.change_TG[4], mask=self.change_TG[5], gw=self.change_TG[3], dev=self.change_TG[1])
