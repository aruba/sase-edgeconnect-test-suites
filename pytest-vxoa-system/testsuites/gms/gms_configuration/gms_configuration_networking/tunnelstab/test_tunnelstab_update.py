import pytest
from api.common.gms_apmgm_dependency import *
from api.common.globals import ApMgmGlobals

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.TestTunnelstabUpdate
]
class TestTunnelstabUpdate(unittest.TestCase):
    """
    Verify the function of button 'Update' works well in tunnels tab.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(LoginGms().login())
       
    def test_tunnelstabUpdate(self):
        self.step.genStep('Select option "Tunnels" from Tabs.')
        ttg = TunnelsTabGms()
        menugms = MenuGms()
        menugms.open(ttg.menu_nav[0], ttg.menu_nav[1])
        self.gms_window = Sel().getCurrentWindow()
        
        self.step.genStep('Select a appliance in the tree-menu.')
        self.other_app = ApMgmGlobals.getOtherAppliance()
        test_app = self.other_app['mgmt_addr'] + ' ' + '(' + self.other_app['name'].upper() + ')'
        DynaTreeGms().select(test_app)
        
        self.step.genStep('Open another window and log into the tunnels page of the appliance.')
        self.app_window = Sel().openNewWindow()
        Sel().switchWindow(self.app_window)
        assert_true(LoginAp(self.other_app).login())
        self.tunnelap = ConfTunnelsAp()
        time.sleep(3)
        
        self.step.genStep('Add a tunnel.')
        self.tunnel_name = genRandomChar("alphabet", random.randint(1, 8))
        remote_ip = genIpAddr()[0]
        mode = 'gre'
        self.tunnelap.be.button(ui_name=self.tunnelap.el['button def_add_tunnel']).click()
        self.tunnelap.tb.set(value={self.tunnelap.el['table name']:self.tunnel_name, self.tunnelap.el['table remote_ip']:remote_ip, self.tunnelap.el['table mode']:mode})
        self.tunnelap.be.button(ui_name=self.tunnelap.el['button def_apply']).click()
        self.tunnelap.waitWaitingDialogInvisiable()
        self.step.genStep('Sleep 120s and click Refresh button')
        time.sleep(120)
        self.tunnelap.be.button(ui_name=self.tunnelap.el['button refresh']).click()
        self.tunnelap.waitWaitingDialogInvisiable()
        tunnel_conf = self.tunnelap.tb.data(columns=['', self.tunnelap.el['table auto_discover_mtu'], self.tunnelap.el['table auto_max_bw'], self.tunnelap.el['table admin_state'], self.tunnelap.el['table uptime'], self.tunnelap.el['table mtu'], self.tunnelap.el['table advanced_tunnel'], self.tunnelap.el['table alert_tunnel']], included=False)
        self.step.genInfo('The tunnel info in GMS are %s' % tunnel_conf)
        
        self.step.genStep('Switch to GMS and click the update button.')
        Sel().switchWindow(self.gms_window)
        time.sleep(30)
        ttg.be.icon(attr=ttg.be.el['common_element']['icon refresh_btn']).click(2)
        
        self.step.genStep('Verify the tunnel data has been updated.')
        verify_data = ttg.tb.data(columns=[ttg.el['table tunnel_name'], ttg.el['table hdr_oper_status'],
                        ttg.el['table hdr_local_ip'], ttg.el['table hdr_remote_ip'], ttg.el['table hdr_max_bw'], ttg.el['table hdr_mode']], included=True)
        
        self.step.genInfo('Expected: %s. Actual: %s' % (tunnel_conf, verify_data))
        assert_true(assertRecordsEqual(tunnel_conf, verify_data))
        
    def tearDown(self):
        try:
            Sel().switchWindow(self.gms_window)
            LogoutGms().logout()
            Sel().switchWindow(self.app_window)
            self.step.genStep('Delete the test tunnnel.')
            self.tunnelap.tb.delete(row=self.tunnel_name, interval=1)
            self.tunnelap.be.button(ui_name=self.tunnelap.el['button def_apply']).click()
            self.tunnelap.waitWaitingDialogInvisiable()
            LogoutAp().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
