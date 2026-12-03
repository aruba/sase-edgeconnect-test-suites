import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_route_leakage,
    pytest.mark.test_05_verify_route_leakage_enabled_functionality_after_reboot
]
class Test05VerifyRouteLeakageEnabledFunctionalityAfterReboot(SystemVxoaRouteLeakageTemp, TestCase):
    """
    Verify the functionality of route leakage enabled after save and reboot of an appliance.
    VXOA-60027: Verify the functionality of route leakage enabled after save and reboot of an appliance
    Keywords: Route Leakage, Import Management Route to Datapath Routing Table
    author: lab_user
    """

    def init(self):
        pass

    def test_05_verify_route_leakage_enabled_functionality_after_reboot(self):
        self.step.genStep("Enable route leakage")
        self.route_leakage(self.spsessions[0], enable=True)
        self.step.genStep("Configure non-default static route with nexthop as datapath outgoing interface")
        self.prefix = self.static_route_prefix.split("/")[0]
        self.mask = self.static_route_prefix.split("/")[1]
        self.spsessions[0].execute("ip route %s /%s %s %s" % (self.prefix, self.mask, self.tg_ip, self.interface))
        self.step.genStep("Verify the above added non-default static route is present in management route table")
        status = self.verify_mgmt_route(self.sps[0], route=self.static_route_prefix, nexthop=self.tg_ip)
        assert_true(status, "Added non-default route %s is not shown in management route table" % self.static_route_prefix)
        self.step.genInfo("Above added non-default static route is present in management route table")
        self.step.genStep("With Route Leakage Enabled: Verify non-default static route added to management table above is leaked to datapath table")
        status = self.verify_dp_subnet(self.sps[0], subnet=self.static_route_prefix, nexthop=self.tg_ip)
        assert_true(status, "Non-default static route added to management table is not leaked to datapath table")
        self.step.genInfo("Non-default static route added to management table is leaked to datapath table")
        self.step.genStep("Reboot the appliance")
        self.spsessions[0].reboot(rebootTimeout=300)
        self.step.genStep("After reboot: Verify the above added non-default static route is present in management route table")
        status = self.verify_mgmt_route(self.sps[0], route=self.static_route_prefix, nexthop=self.tg_ip)
        assert_true(status, "After reboot, Added non-default route %s is not shown in management route table" % self.static_route_prefix)
        self.step.genInfo("After reboot, Above added non-default static route is present in management route table")
        self.step.genStep("After reboot, With Route Leakage Enabled: Verify non-default static route added to management table above is leaked to datapath table")
        status = self.verify_dp_subnet(self.sps[0], subnet=self.static_route_prefix, nexthop=self.tg_ip)
        assert_true(status, "After reboot, non-default static route added to management table is not leaked to datapath table")
        self.step.genInfo("After reboot, non-default static route added to management table is leaked to datapath table")

    def tearDown(self):
        self.step.genStep("Remove above added non-default static route")
        self.spsessions[0].execute("no ip route %s /%s %s" % (self.prefix, self.mask, self.tg_ip))
