import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_multi_regions,
    pytest.mark.networking_multi_regions,
    pytest.mark.test_multi_regions_subnet_sharing_bindings_debug_commands
]
class TestMultiRegionsSubnetSharingBindingsDebugCommands(SystemVxoaMultiRegionsTemp, TestCase):
    """
    VXOA-52869: Multi-Region16: Verification of Subnet sharing bindings Debug Commands

    author: yizhang
    """
    def init(self):
        self.sp_names = ['a1', 'a2', 'a3', 'c1', 'c2', 'c3']
        self.nepk = [self.ecva1_nepk, self.ecva2_nepk, self.ecva3_nepk,
                     self.ecvc1_nepk, self.ecvc2_nepk, self.ecvc3_nepk]
        self.hubs = ['a1', 'a2', 'c1']

    def test_multi_regions_subnet_sharing_bindings_debug_commands(self):
        for i, spsession in enumerate(self.spsessions):
            self.step.genStep("Execute CLI command 'show subnet debug module' on %s." % self.sp_names[i])
            response = spsession.execute("show subnet debug module")
            response_rest = getGmsRestSession(GmsRestURL.SUBNETS_FALSE_NEPK % self.nepk[i])['moduleInfo']
            exp_role = 'Hub' if self.sp_names[i] in self.hubs else 'Spoke'
            act_role = re.findall(r'network role.*?(\w+)', response)[0]
            self.step.genInfo("Verify CLI role exp: %s, act: %s." % (exp_role, act_role))
            assert_equal(exp_role, act_role)
            self.step.genInfo("Verify Rest role exp: %s, act: %s." % (exp_role, response_rest['network role']))
            assert_equal(exp_role, response_rest['network role'])
            if exp_role == 'Hub':
                mrss = re.findall(r'mrss enabled.*?(\w+)', response)[0]
                self.step.genInfo("Verify CLI mrss is enabled for hub appliance.")
                assert_equal(mrss, 'true')
                self.step.genInfo("Verify Rest mrss is enabled for hub appliance.")
                assert_true(response_rest['mrss enabled'])