import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_TE_1076_VXOA_67995 import *

pytestmark = [
    pytest.mark.systemtest_cfd_te_1076,
    pytest.mark.test_02_CFD_TE_1076_VXOA_67995_remove_applied_overlays
]
class Test02CFDTE1076VXOA67995RemoveAppliedOverlays(SystemVxoaTE1076VXOA67995CFDTemp, TestCase):
    """
    VXOA-68933: TE-1076 Incorrect route peer selection (VXOA-67995)
                VXOA-67995 Incorrect route peer selection
                Scenario2: Upon removal one of the applied overlay, respective bonded tunnel id is not removed
                from the respective peer-index of peer-overlay table.
    author: rbaranwal
    Test steps:
        1. Apply overlays Catchall1-7 for appliances ecva, ecvb and ecvd.
        2. Verify tunnels up count for appliances ecva, ecvb and ecvd.
        3. Verify the overlay tunnels ids are in proper order in the overlay peer table.
            i. Get the overlays priorities/position in overlay peer table.
            ii. Grab the Overlay tunnel ids for respective overlays.
            iii. verify that the overlay peer table is populated correctly and in order.
        4. Remove applied Overlay Catchall1 from ecva.
        5. Verify tunnels up count for appliances ecva.
        6. Verify overlay peer table on ecvb for appliance ecva, and first field should be empty.
        7. Apply back overlay Catchall1 and remove overlays Catchall3 and Catchall4 from appliance ecva.
        8. Verify tunnels up count for appliances ecva.
        9. Verify overlay peer table on ecvb for appliance ecva.
        10. Remove all the overlays for appliance ecva.
        11. Verify overlay peer table on ecvb for appliance ecva. It should be all empty.
        12. Apply overlays Catchall1-7 for appliance ecva.
        13. Verify tunnels up count for appliances ecva.
        14. Verify overlay peer table on ecvb for appliance ecva, all the fields must be populated.
        15. Remove and apply back overlays Catchall1-7 on appliance ecvb.
        16. Verify tunnels up count for appliances ecvb.
        17. Verify overlay peer table on ecvb for appliance ecva, all the fields must be populated.
    Supported VXOA version: 9.1.7+
    Feature:
    Category/Group: systemtest_cfd_te_1076
    """
    def test_02_CFD_TE_1076_VXOA_67995_remove_applied_overlays(self):

        # Apply BIOs Catchall1-7 on appliance ecva, ecvb and ecvd
        for bioname in self.BIOs:
            self.applyBIO(BIO=bioname, sps=[self.sp_hub, self.sp_spoke1, self.sp_spoke3])
        self.verifyTunnelsUpCount(self.sp_hub, 16)
        self.verifyTunnelsUpCount(self.sp_spoke1, 8)
        self.verifyTunnelsUpCount(self.sp_spoke3, 8)
        # Verify the overlay tunnels ids are in proper order in the overlay peer table.:
        overlay_dict = dict()
        overlay_pos_dict = dict()
        # Get the overlays priorities
        cmd = "sc tunbug noo | grep 'Overlay Name'"
        spsession = self.spsession[self.sp_hub['name']]
        applianceCliToShell(spsession)
        output = spsession.execute(cmd)
        applianceShellToCli(spsession)
        lines = output.splitlines()
        for line in lines:
            match = re.search(r'Overlay Name\(ID\)\(Zone\):\s*(.*)\((\d+)\)\(\d+\)', line)
            if match:
                overlay_name = match.group(1)
                overlay_peer_table_pos = match.group(2)
                overlay_dict[overlay_name] = {'overlay_peer_table_pos': ''}
                overlay_dict[overlay_name]['overlay_peer_table_pos'] = overlay_peer_table_pos
                overlay_pos_dict[overlay_peer_table_pos] = overlay_name

        # Grab the Overlay tunnel ids for respective overlays
        for bioname in self.BIOs:
            tunnel_id = ""
            tunnel_name = "to_" + self.sp_spoke1['name'] + "_" + bioname
            cmd = "show tunnel " + tunnel_name + " dump"
            output = spsession.execute(cmd)
            lines = output.splitlines()
            for line in lines:
                match = re.search(r'tp_tunnel_id:\s+(\d+)', line)
                if match:
                    tunnel_id = match.group(1)
                    break
            assert_true(tunnel_id, "Tunnel ID could not be retrieved from the command output")
            overlay_dict[bioname]['tunnel_id'] = tunnel_id
        # From the above 2 steps, verify that the overlay peer table is populated correctly and in order.
        pattern = r'(\s*{}\|\s*{}\|\s*{}\|\s*{}\|\s*{}\|\s*{}\|\s*{})'.format(
            overlay_dict[overlay_pos_dict["1"]]['tunnel_id'],
            overlay_dict[overlay_pos_dict["2"]]['tunnel_id'],
            overlay_dict[overlay_pos_dict["3"]]['tunnel_id'],
            overlay_dict[overlay_pos_dict["4"]]['tunnel_id'],
            overlay_dict[overlay_pos_dict["5"]]['tunnel_id'],
            overlay_dict[overlay_pos_dict["6"]]['tunnel_id'],
            overlay_dict[overlay_pos_dict["7"]]['tunnel_id'])
        assert_true(self.check_overlay_peer_table(self.sp_hub, self.hex_sys_id_spoke1, pattern),
                    "Overlay peer table is not correctly populated.")

        nepk = self.gmsrest.getAppliancesNepk(self.sp_spoke1['name'])
        # Remove applied Overlay Catchall1 from spoke appliance i.e. ecva
        self.gmsrest.removeApplyOverlay(nepk=nepk, overlayid=1)
        time.sleep(120)
        self.verifyTunnelsUpCount(self.sp_spoke1, 7)
        pattern = r'(\s*N\s*\|\s*\d+\|\s*\d+\|\s*\d+\|\s*\d+\|\s*\d+\|\s*\d+)'
        assert_true(self.check_overlay_peer_table(self.sp_hub, self.hex_sys_id_spoke1, pattern),
                    "Overlay peer table is not correctly populated.")

        # Apply overlay Catchall1
        self.applyBIO(BIO='Catchall1', sps=[self.sp_spoke1])
        # Remove overlays Catchall3 and Catchall4
        self.gmsrest.removeApplyOverlay(nepk=nepk, overlayid=3)
        self.gmsrest.removeApplyOverlay(nepk=nepk, overlayid=4)
        time.sleep(120)
        self.verifyTunnelsUpCount(self.sp_spoke1, 6)

        pattern = r'(\s*\d+\|\s*\d+\|\s*N\s*\|\s*N\s*\|\s*\d+\|\s*\d+\|\s*\d+)'
        assert_true(self.check_overlay_peer_table(self.sp_hub, self.hex_sys_id_spoke1, pattern),
                    "Overlay peer table is not correctly populated.")

        # Remove all the remaining applied overlays from spoke1 i.e. ecva
        for i in [1, 2, 5, 6, 7]:
            self.gmsrest.removeApplyOverlay(nepk=nepk, overlayid=i)
        self.verifyTunnelsUpCount(self.sp_spoke1, 0)

        spsession_hub = self.spsession[self.sp_hub['name']]
        cmd = "tunbug no2 | grep %s" % str(self.hex_sys_id_spoke1)[-4:]
        applianceCliToShell(spsession_hub)
        output = spsession_hub.execute(cmd)
        applianceShellToCli(spsession_hub)
        if output:
            # There shouldn't have any output generated
            assert_true(False, "Empty response expected, but seems there is values populated in overlay peer table.")
        # Apply overlays Catchall1-7
        for bioname in self.BIOs:
            self.applyBIO(BIO=bioname, sps=[self.sp_spoke1])
        self.verifyTunnelsUpCount(self.sp_spoke1, 8)

        pattern = r'(\s*\d+\|\s*\d+\|\s*\d+\|\s*\d+\|\s*\d+\|\s*\d+\|\s*\d+)'
        assert_true(self.check_overlay_peer_table(self.sp_hub, self.hex_sys_id_spoke1, pattern),
                    "Overlay peer table is not correctly populated.")


        # Remove the overlays from sp_hub i.e. ecvb and verify the overlay peer table.
        nepk = self.gmsrest.getAppliancesNepk(self.sp_hub['name'])
        for i in range(1,8):
            self.gmsrest.removeApplyOverlay(nepk=nepk, overlayid=i)
        self.verifyTunnelsUpCount(self.sp_hub, 0)
        for bioname in self.BIOs:
            self.applyBIO(BIO=bioname, sps=[self.sp_hub])
        self.verifyTunnelsUpCount(self.sp_hub, 16)

        pattern = r'(\s*\d+\|\s*\d+\|\s*\d+\|\s*\d+\|\s*\d+\|\s*\d+\|\s*\d+)'
        assert_true(self.check_overlay_peer_table(self.sp_hub, self.hex_sys_id_spoke1, pattern),
                    "Overlay peer table is not correctly populated.")

    def tearDown(self):
        self.gmsrest.removeApplyOverlay()
