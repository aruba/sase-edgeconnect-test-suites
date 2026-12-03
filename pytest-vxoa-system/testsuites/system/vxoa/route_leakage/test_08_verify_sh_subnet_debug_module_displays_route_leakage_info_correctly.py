import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_route_leakage,
    pytest.mark.test_08_verify_show_subnet_debug_module_displays_route_leakage_info_correctly
]
class Test08VerifyShowSubnetDebugModule(SystemVxoaRouteLeakageTemp, TestCase):
    """
    Verify show subnet debug module command output displays route leakage information correctly.
    VXOA-60030: Verify show subnet debug module command output displays route leakage information correctly
    Keywords: Route Leakage, Import Management Route to Datapath Routing Table
    author: lab_user
    """

    def init(self):
        pass

    def test_08_verify_show_subnet_debug_module_displays_route_leakage_info_correctly(self):
        self.step.genStep("Enable route leakage")
        self.route_leakage(self.spsessions[0], enable=True)
        time.sleep(2)
        self.step.genStep("Verify 'show subnet debug module' shows 'allow management to leak' field set to 'true'")
        result = self.parse_sh_subnet_deb_mod(self.spsessions[0])
        route_leakage_status = result['route_leakage']
        assert_true(route_leakage_status=='true', "Route leakge status is shown incorrecty in show \
                         subnet debug module cmd output, Actual:%s, Expected:true" % route_leakage_status)
        self.step.genStep("Disable route leakage")
        self.route_leakage(self.spsessions[0], enable=False)
        time.sleep(2)
        self.step.genStep("Verify 'show subnet debug module' shows 'allow management to leak' field set to 'false'")
        result = self.parse_sh_subnet_deb_mod(self.spsessions[0])
        route_leakage_status = result['route_leakage']
        assert_true(route_leakage_status=='false', "Route leakge status is shown incorrecty in show \
                         subnet debug module cmd output, Actual:%s, Expected:false" % route_leakage_status)

    def tearDown(self):
        self.step.genStep("Keep route leakage in default state, that is Enabled state")
        self.route_leakage(self.spsessions[0], enable=True)
