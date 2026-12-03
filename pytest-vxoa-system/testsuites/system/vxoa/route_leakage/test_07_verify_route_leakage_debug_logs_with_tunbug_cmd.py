import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_route_leakage,
    pytest.mark.test_07_verify_route_leakage_debug_logs_with_tunbug_cmd
]
class Test07VerifyRouteLeakageDebugLogsWithTunbugCmd(SystemVxoaRouteLeakageTemp, TestCase):
    """
    Verify debug logs are shown for route leakage using tunbug commands.
    The management cache table can be displayed via the tunbug command tunbug 77b.
    The management cache prefix table can be displayed via the tunbug command tunbug 77j.
    VXOA-60029: Verify debug logs are shown for route leakage using tunbug commands 
    Keywords: Route Leakage, Import Management Route to Datapath Routing Table
    author: lab_user
    """

    def init(self):
        pass

    def test_07_verify_route_leakage_debug_logs_with_tunbug_cmd(self):
        self.step.genStep("Enable route leakage")
        self.route_leakage(self.spsessions[0], enable=True)
        self.step.genStep("Configure non-default static route with nexthop as datapath outgoing interface")
        self.prefix = self.static_route_prefix.split("/")[0]
        self.mask = self.static_route_prefix.split("/")[1]
        self.spsessions[0].execute("ip route %s /%s %s %s" % (self.prefix, self.mask, self.tg_ip, self.interface))
        self.step.genStep("Verify that above added non-default static route is present in management route table")
        status = self.verify_mgmt_route(self.sps[0], route=self.static_route_prefix, nexthop=self.tg_ip)
        assert_true(status, "Added non-default route %s is not shown in management route table" % self.static_route_prefix)
        self.step.genInfo("Above added non-default static route is present in management route table")
        self.step.genStep("With Route Leakage Enabled: Verify non-default static route added to management table above is leaked to datapath table")
        status = self.verify_dp_subnet(self.sps[0], subnet=self.static_route_prefix, nexthop=self.tg_ip)
        assert_true(status, "Non-default static route added to management table is not leaked to datapath table")
        self.step.genInfo("Non-default static route added to management table is leaked to datapath table")
        self.step.genStep("Veirfy tunbug 77b output")
        self.parse_tunbug_77b(self.spsessions[0], prefix=self.static_route_prefix, nexthop=self.tg_ip, gw_intf=self.interface)
        self.step.genStep("Verify tunbug 77j output")
        self.parse_tunbug_77j(self.spsessions[0])

    def tearDown(self):
        self.step.genStep("Remove above added non-default static route")
        self.spsessions[0].execute("no ip route %s /%s %s" % (self.prefix, self.mask, self.tg_ip))
