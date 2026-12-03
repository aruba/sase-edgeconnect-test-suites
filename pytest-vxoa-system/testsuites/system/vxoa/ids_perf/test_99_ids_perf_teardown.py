import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ids_perf,
    pytest.mark.test_99_ids_perf_teardown
]
class Test99IDSPerfTeardown(SystemVxoaIDSPerfTemp, TestCase):
    """
    Testcase to cleanup the base config after IDS performance tests.
    VXOA-XXXXX Testcase to cleanup the base config after IDS performance tests 
    author: lab_user
    """

    def init_sps(self):
        #self.spa = "a"
        #self.spb = "b"
        pass

    def init(self):
        self.tCli = TunnelsCli()

    def test_99_ids_perf_teardown(self):
        # Disable IDS on Appliances
        self.step.genStep("Disable IDS on appliances using appliance CLI")
        for spsession in self.sspsessions:
            self.disable_ids_with_sp_cli(spsession)

        # Delete security policy created for IDS inspect
        self.step.genStep("Delete security policy created for IDS inspect")
        for sp in self.sps:
            src_zone_id = self.get_zone_id_from_sp(self.sps[0], zone_name=self.zones[0])
            dst_zone_id = src_zone_id
            self.delSecurityPolicy(smap='map1', from_zone_id=src_zone_id, to_zone_id=dst_zone_id, sps=[sp])

        # Delete tunnels
        self.step.genStep("Delete tunnels from appliances")
        self.delete_tunnels()

        self.step.genStep("Verify that IDS is disabled on appliances")
        for sp in self.sspsessions:
            status = self.is_ids_enabled(sp)
            assert_false(status, 'IDS did not get disabled on %s' % sp.hostname)

