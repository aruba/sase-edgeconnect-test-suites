import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_route_leakage,
    pytest.mark.test_00_route_leakage_setup
]
class Test00RouteLeakageSetup(SystemVxoaRouteLeakageTemp, TestCase):
    """
    Prepare the setup by enabling segmentation and updating deployment profile
    VXOA-60022: Prepare the setup by enabling segmentation and updating deployment profile
    Keywords: Route Leakage, Import Management Route to Datapath Routing Table
    author: lab_user
    """

    def init(self):
        pass

    def test_00_route_leakage_setup(self):
        self.vrf_init()
        self.add_segments()  # Enable segmentation, delete existing segments, and add new segments
        #self.set_label()
        # Update deployment profile
        self.update_deployment_profile_vrf(self.sps[0], interfaces=[self.interface],
                 only_vrf_update=True, vrfs=[self.default_vrf], zones=self.zones) # This is called to set labels, vrfs, fwmodes and zones on interfaces
