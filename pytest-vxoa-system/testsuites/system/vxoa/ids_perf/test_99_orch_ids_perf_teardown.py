import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ids_perf,
    pytest.mark.test_99_orch_ids_perf_teardown
]
class Test99OrchIDSPerfTeardown(SystemVxoaIDSPerfTemp, TestCase):
    """
    Testcase to cleanup the base config after IDS performance tests (testbed uses Orchestrator).
    VXOA-XXXXX Testcase to cleanup the base config after IDS performance tests (testbed uses Orchestrator) 
    author: lab_user
    """

    def init_sps(self):
        #self.spa = "a"
        #self.spb = "b"
        pass

    def init(self):
        self.tCli = TunnelsCli()

    def test_99_orch_ids_perf_teardown(self):
        # Delete security policy created for IDS inspect
        self.step.genStep("Delete security policy created for IDS inspect")
        for sp in self.sps:
            src_zone_id = self.get_zone_id_from_sp(self.sps[0], zone_name=self.zones[0])
            dst_zone_id = src_zone_id
            self.delSecurityPolicy(smap='map1', from_zone_id=src_zone_id, to_zone_id=dst_zone_id, sps=[sp])

        # Remove applied overlay and delete overlay
        self.step.genStep("Remove applied overlay and delete overlay")
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()

        # Disable IDS on Appliances from Orchestrator
        self.step.genStep("Disable IDS on appliances from Orchestrator")
        for spsession in self.sspsessions:
            self.disable_ids_from_orch(self.sps)

        self.step.genStep("Verify that IDS is disabled on appliances")
        ids_status = self.is_ids_enabled_from_orch(self.sps)
        logging.info("ids_status is %s" % ids_status)
        for status, sp in zip(ids_status, self.sps):
            assert_false(status, 'IDS did not get disabled on %s' % sp['name'])
