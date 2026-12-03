import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_datapath,
    pytest.mark.test_VRF_datapath_TC61_check_defaultSNAT
]
class TestVrfDatapathCheckDefaultSNAT(SystemVrfDatapathTemp, TestCase):
    """
    VXOA-56477
    Steps:
    Verify that s-nat is enabled by default for all the rules created in D-NAT table
    author: D.Daneswari
    """
    def init(self):
        pass
    def test_VRF_datapath_TC61_check_defaultSNAT(self):
        self.check_defaultIntersegment_SNAT()