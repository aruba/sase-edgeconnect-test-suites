import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.networking_vrrp_vrf_extended,
    pytest.mark.test_vrrp_tc_99_teardown
]
class testVrrpTc99Teardown(SystemVxoaVRFTemp, TestCase):
    """
    VXOA-:
    Set default segment on Appliances
    deleting added Dnat rule and FWZ security rules from Red to Green.
    Delete overlay
    author: Pavan
    """
    def setUp(self):
        self.vrf_init()
        self.default_list = ["Default", "Default", "Default"]

    def test_vrrp_tc_99_teardown(self):

        #configire Deployment  page of 3 appliances.
        #delete_segments() will delete seg, before that it configures default seg to all ifaces
        # and also deletes added rules
        self.delete_segments()
        self.removeBIO()

    def tearDown(self):
        try:
            self.step.genStep("Tear Down ")
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
