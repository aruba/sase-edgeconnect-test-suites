import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_saas,
    pytest.mark.test_avc_saas_zz_teardown
]
class TestAvcSaasZzTeardown(TestCase):
    """
    Tear down: Restore basic configuration for testbed sqasaasaws
    - Tunnel Up
    - Route map entry for ochestrator access
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def test_avc_saas_zz_teardown(self):
        resetTunnel(self.spsessions, self.sps)
        for i, spsession in enumerate(self.spsessions):
            deleteRoutePolicies(spsession)
            cmds = [x for x in self.sps[i]['init_script'].splitlines() if "route-map" in x]
            list(map(lambda x: spsession.execute(x), cmds))
            spsession.execute("write memory")

    def tearDown(self):
        list(map(lambda x: x.close(), self.spsessions))
