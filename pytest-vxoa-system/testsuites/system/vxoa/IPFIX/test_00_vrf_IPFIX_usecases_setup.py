import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.IPFIX,
    pytest.mark.test_00_vrf_IPFIX_usecases_setup
]
class TestaavrfIPFIXusecasessetup(FlowExport, TestCase):
    """
    Setup for vrf IPFIX use cases.
    author: NatashaT
    """

    def test_00_vrf_IPFIX_usecases_setup(self):
        self.add_segments()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sps[0]) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sps[1]) # This is called to set labels, vrfs, fwmodes and zones on interfaces


