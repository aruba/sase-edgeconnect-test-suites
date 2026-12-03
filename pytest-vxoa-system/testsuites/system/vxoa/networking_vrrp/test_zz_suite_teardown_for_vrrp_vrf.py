import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.networking_vrrp_vrf,
    pytest.mark.test_zz_suite_teardown_for_vrrp_vrf
]
class Test_zz_suite_teardown_for_vrf_vrrp(SystemVxoaVRFTemp, TestCase):
    """
    VXOA-:
    Set default segment on Appliances
    deleting added Dnat rule and FWZ security rules from Red to Green.
    author: Daneswari
    """
    def setUp(self):
        self.vrf_init()
        self.default_list = ["Default", "Default", "Default"]

    def test_zz_suite_teardown_for_vrrp_vrf(self):
        #configire Deployment  page of 3 appliances.
        #delete_segments() will delete seg, before that it configures default seg to all ifaces
        # and also deletes added rules
        self.delete_segments()