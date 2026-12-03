import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.TestTunnelstabPtUpdateCheckTableData
]
class TestTunnelstabPtUpdateCheckTableData(unittest.TestCase):
    """
    Sel-1412:Verify passthrough tunnel data is showed and updated correctly in tunnels tab.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
       
    def test_tunnelstabPtUpdateCheckTableData(self):
        self.step.genStep('Delete all tunnels.')
        self.spa = ApMgmGlobals.getAppliance()
        self.spb = ApMgmGlobals.getOtherAppliance()
        self.spas = ApplianceSession(self.spa)
        self.spbs = ApplianceSession(self.spb)
        deleteTunnel([self.spas,self.spbs])

        self.step.genStep('Select option "Tunnels" from Tabs.')
        tun_tab = TunnelsTab()
        menu = Menu()
        menu.open(tun_tab.menu_nav[0], tun_tab.menu_nav[1])

        self.step.genStep('Select all tree menu.')
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])

        self.step.genStep('Switch to passthrough tunnel table.')
        tun_tab.be.button(ui_name=tun_tab.el['button def_passthrough']).click(2)
        
        self.step.genStep('Verify passthrough table only show no data message for two appliances.')
        assert_true(tun_tab.be.text(ui_name=tun_tab.el['text no_data_message'], num=1, ignore_hidden=True).is_displayed())
        assert_true(tun_tab.be.text(ui_name=tun_tab.el['text no_data_message'], num=2, ignore_hidden=True).is_displayed())

        self.step.genStep('Create passthrough tunnels between the two appliances.')
        createPtTunnels([self.spas, self.spbs])

        self.step.genStep('Wait 2 mins and verify message "2 mins" behind refresh button is showed.')
        time.sleep(120)
        time_msg = tun_tab.be.text(ui_name='2 mins')
        assert_true(time_msg.is_displayed())

        self.step.genStep('Click refresh button and verify message "2 mins" is concealed.')
        tun_tab.be.button(ui_name=tun_tab.el['button def_refresh']).click()
        assert_false(time_msg.is_existed())

        self.step.genStep('Verify tunnel data is updated successfully in GMS web page.')
        tun_tab.waitProgressBarInvisiable()
        assertRecordsEqual(tun_tab.tb.data([tun_tab.el['table pt_pt_tunnel'], tun_tab.el['table pt_mode'], tun_tab.el['table pt_max_bw'], tun_tab.el['table pt_nat'], tun_tab.el['table pt_peer_service']]),
                           [['ptt1', 'no_encap', True, 'none', ''], ['ptt2', 'no_encap', True, 'none', '']])
        
    def tearDown(self):
        try:
            self.step.genStep('Restore the tunnels.')
            deleteTunnel([self.spas,self.spbs])
            resetTunnel([self.spas,self.spbs])
            self.spas.close()
            self.spbs.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
