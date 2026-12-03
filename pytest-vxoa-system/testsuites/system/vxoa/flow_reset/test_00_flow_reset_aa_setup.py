import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_flow_reset_temp import SystemVxoaFlowResetTemp


pytestmark = [
    pytest.mark.systemtest_vxoa_flow_reset,
    pytest.mark.test_00_flow_reset_aa_setup
]
class TestDhcpFailoverSetup(SystemVxoaVRFTemp,SystemVxoaFlowResetTemp, TestCase):
    """
    Setup for flow reset Test Cases.

    author: jkumar
    """

    def setUp(self):
        self.init()
        self.tg= self.drive_data['tgs']
        self.tgs = createSpecificTgInfos(tgs_name=self.tg, params_match_rule='full')
        self.tgs[0]['tgsess'].execute("service network restart")

    def test_00_flow_reset_aa_setup(self):
        self.update_deployment_profile(
            sp=self.sps[0], all_update=False, label_update=True, interfaces=[
                "wan0", "wan1"], labels=[self.dep_labels[0], self.dep_labels[1]])
        self.removeBIO()
        self.delete_segments()
        self.disable_vrf()
        self.remove_zones()


    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
