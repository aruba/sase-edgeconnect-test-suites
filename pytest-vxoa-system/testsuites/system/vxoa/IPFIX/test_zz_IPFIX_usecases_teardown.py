import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.IPFIX,
    pytest.mark.test_zz_IPFIX_usecases_teardown
]
class TestzzIPFIXusecasesteardown(FlowExport, TestCase):
    """
    Clear configurations done for vrf IPFIX use cases.
    author: Natasha
    """

    def test_zz_IPFIX_usecases_teardown(self):

        self.update_deployment_profile_vrf(self.sps[0]) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sps[1]) # This is called to set labels, vrfs, fwmodes and zones on interfaces        self.delete_segments()

        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

        postGmsRestSession(GmsRestURL.ZONES, {})


        # post_data = {"enable": False}
        # postGmsRestSession(tail_url='vrf/config/enable', post_data=post_data)