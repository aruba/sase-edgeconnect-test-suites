import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_app_detect,
    pytest.mark.test_zz_vrf_app_detect_teardown
]
class TestVrfappDetectTeardown(SystemVxoaVrfAppDetectTemp, TestCase):
    """
    VXOA-57384: Clear configurations done for vrf app detection.
    author: srath
    """
    def init(self):
        self.change_interfaces = [self.change_interface[0]]
        self.changed_ips = [self.change_interface[1]]
        self.old_ips = [self.old_interface[1]]

    def test_zz_vrf_app_detect_teardown(self):
        # reverting the changes in appliance interface and TG
        self.update_deployment_profile(self.sp2, all_update=False, ip_update=True, interfaces=self.change_interfaces, ips=self.old_ips)
        self.set_tg_interface_ip(tg=self.change_TG[0], int=self.change_TG[1], ip=self.old_TG[2], mask="255.255.255.0")
        self.add_tg_route(tg=self.change_TG[0], target_network=self.change_TG[4], mask=self.change_TG[5], gw=self.old_TG[3], dev=self.change_TG[1])
        self.delete_segments()
        self.gmsrest.removeApplyOverlay()