import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


# from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp
# from templates.vxoa.system_vrf_orphan_child_interface_temp import SystemVrfOrphanChildInterfaceTemp

pytestmark = [
    pytest.mark.test_orphan_child_interface,
    pytest.mark.test_zz_vrf_orphan_child_interface_teardown
]
class TestVrfOrphanChildInterfaceTeardown(SystemVrfOrphanChildInterfaceTemp, TestCase):
    """
    VXOA-71422: Testcase to clear configuration for orphan child interface.
    Test steps:
    1. Delete segment
    2. Remove applied overlay and del them
    3. Update deployment profile to default config
    4. Configure VRRP
    Category/group:
    Supported VXOA version: 9.4.1.x
    Feature: Orphan child interface
    author: Mayur Chavda
    """

    def test_zz_vrf_orphan_child_interface_teardown(self):
        self.delete_segments()
        self.disable_vrf()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.configVRRPByRest(sps=self.HA_appliances)

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
