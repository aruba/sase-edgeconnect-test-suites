import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_TE_1076_VXOA_67995 import *

pytestmark = [
    pytest.mark.systemtest_cfd_te_1076,
    pytest.mark.test_03_CFD_TE_1076_VXOA_67995_4overlays_spoke1_3overlays_spoke2_with_overlapping
]
class Test03CFDTE1076VXOA679954OverlaysSpoke13OverlaysSpoke2WithOverlapping(SystemVxoaTE1076VXOA67995CFDTemp, TestCase):
    """
    VXOA-68934: TE-1076 Incorrect route peer selection (VXOA-67995)
                VXOA-67995 Incorrect route peer selection
                Scenario3: Primary issue of bonded tunnel ids of the shut-down peer (ecv24) are populated wrongly
                in the peer index of the peer (ecv25) which was brought up subsequently with 1 overlapping overlay
                between ecva and ecvc:
    author: rbaranwal
    Test steps:
        1. Apply overlays Catchall1-7 for appliances ecvb and ecvd.
        2. Verify tunnels up count for appliances ecvb and ecvd.
        3. Apply overlays Catchall1-4 on appliance ecva.
        4. Verify tunnels up count for appliance ecva.
        5. Check overlay peer table on ecvb for appliance ecva and verify only first 4 fields are populated.
        6. Shut down wan0 interface on appliance ecva.
        7. Verify tunnels up count for appliances ecva and ecvb.
        8. Apply overlays Catchall4-7 on appliance ecvc.
        9. Verify tunnels up count for appliance ecvc.
        10. Check overlay peer table on ecvb for appliance ecvc and verify only last 4 fields are populated.
        11. Bring up the wan0 interface on appliance ecva.
        12. Check overlay peer table on ecvb for appliance ecva and verify only first 4 fields are populated.
        13. Check overlay peer table on ecvb for appliance ecvc and verify only last 4 fields are populated.
        14. Remove applied overlays in tearDown.
    Supported VXOA version: 9.1.7+
    Feature:
    Category/Group: systemtest_cfd_te_1076
    """
    def test_03_CFD_TE_1076_VXOA_67995_4overlays_spoke1_3overlays_spoke2_with_overlapping(self):

        # Apply BIOs Catchall1-7 on appliance ecva, ecvb and ecvd
        for bioname in self.BIOs:
            self.applyBIO(BIO=bioname, sps=[self.sp_hub, self.sp_spoke3])
        self.verifyTunnelsUpCount(self.sp_hub, 8)
        self.verifyTunnelsUpCount(self.sp_spoke3, 8)
        for i in range(0, 4):
            self.applyBIO(BIO=self.BIOs[i], sps=[self.sp_spoke1])
        self.verifyTunnelsUpCount(self.sp_spoke1, 5)
        pattern = r'(\s*\d+\|\s*\d+\|\s*\d+\|\s*\d+\|\s*N\s*\|\s*N\s*\|\s*N)'
        assert_true(self.check_overlay_peer_table(self.sp_hub, self.hex_sys_id_spoke1, pattern),
                    "Overlay peer table is not correctly populated.")

        # Shut down the wan0 interface to remove the entries from overlay peer table.
        self.interfaceConfig(self.sp_spoke1, self.wan_int, state=False)
        self.verifyTunnelsUpCount(self.sp_spoke1, 0)
        self.verifyTunnelsUpCount(self.sp_hub, 8)
        # Apply BIOs Catchall4-7 on second appliance, Catchall4 is overlapping overlay between both appliances.
        for i in range(3, 7):
            self.applyBIO(BIO=self.BIOs[i], sps=[self.sp_spoke2])
        self.verifyTunnelsUpCount(self.sp_spoke2, 5)

        pattern = r'(\s*N\s*\|\s*N\s*\|\s*N\s*\|\s*\d+\|\s*\d+\|\s*\d+\|\s*\d+)'
        assert_true(self.check_overlay_peer_table(self.sp_hub, self.hex_sys_id_spoke2, pattern),
                    "Overlay peer table is not correctly populated.")

        # Bring up the wan0 interface and verify the entries in peer overlay table.
        self.interfaceConfig(self.sp_spoke1, self.wan_int, state=True)
        self.verifyTunnelsUpCount(self.sp_spoke1, 5)
        self.verifyTunnelsUpCount(self.sp_hub, 18)

        pattern = r'(\s*\d+\|\s*\d+\|\s*\d+\|\s*\d+\|\s*N\s*\|\s*N\s*\|\s*N\s*)'
        assert_true(self.check_overlay_peer_table(self.sp_hub, self.hex_sys_id_spoke1, pattern),
                    "Overlay peer table is not correctly populated.")

        pattern = r'(\s*N\s*\|\s*N\s*\|\s*N\s*\|\s*\d+\|\s*\d+\|\s*\d+\|\s*\d+)'
        assert_true(self.check_overlay_peer_table(self.sp_hub, self.hex_sys_id_spoke2, pattern),
                    "Overlay peer table is not correctly populated.")

    def tearDown(self):
        self.gmsrest.removeApplyOverlay()

