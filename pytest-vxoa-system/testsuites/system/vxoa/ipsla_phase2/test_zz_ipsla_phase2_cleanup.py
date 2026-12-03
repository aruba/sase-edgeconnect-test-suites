import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla_phase2,
    pytest.mark.test_zz_ipsla_phase2_cleanup
]
class TestIpslaPhase2Cleanup(SystemVxoaIPSLAPhase2Temp, TestCase):
    """
    Cleanup for ipsla phase-2 testcases (it cleans up BGP, vti and tp tunnel).
    author: srath
    """
    def test_zz_ipsla_phase2_cleanup(self):
        self.DeleteallBGP()
        self.DeleteVTI()
        self.DeleteThirdpartyTunnel()