import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.bgp_function,
    pytest.mark.test_bgp_function_redistribute_route_2sp
]
class TestBgpFunctionRedistributeRoute2sp(unittest.TestCase):
    """
    VXOA-30376:Verify function "Redistribute learned BGP routes to Ecorg" can works well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        ApMgmGlobals.APPLIANCE = ApMgmGlobals.getApplianceByIndex(self.drive_data['test_apps'][0])
        assert_true(Login().login())

    def test_BgpFunctionRedistributeRoute2sp(self):
        cbgp = ConfBgp()
        spa_name = ['awa-vx1000a']
        self.sps = []
        for name in spa_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        
        matched_ip = re.match('.*system mode bridge ip (([0-9\.]+)\s*/24)\s*nexthop\s*([0-9\.]*)', self.sps[0]['init_script'], re.S)
        local_ip = matched_ip.group(2)
        self.remote_ip = remote_ip = matched_ip.group(3)
        asn100 = '100'
        asn101 = '101'
        self.step.genStep('Enable BGP function with Router ID "{0}" and asn "{1}" in appliance "{2}".'.format(local_ip, asn100, spa_name[0]))
        cbgp.be.switch(ui_name=cbgp.el['switch def_enable']).set(True)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox def_route'], axes='following', section=cbgp.el['switch def_enable']).set(local_ip)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox def_system'], axes='following', section=cbgp.el['switch def_enable']).set(asn100)
        
        self.step.genStep('Add a bgp peer of vr2 with Router ID "{0}" and asn "{1}".'.format(remote_ip, asn101))
        cbgp.be.button(ui_name=cbgp.el['button def_add']).click(3)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox p_ip'],section=cbgp.el['section p_add'],axes='following').set(remote_ip)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox p_asn'],section=cbgp.el['section p_add'],axes='following').set(asn101)
        cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_enable_pass'],section=cbgp.el['section p_add'],axes='following').set(True)
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox p_pass'],section=cbgp.el['section p_add'],axes='following').set('admin')
        cbgp.be.inputbox(ui_name=cbgp.el['inputbox p_con_pass'],section=cbgp.el['section p_add'],axes='following').set('admin')
        cbgp.be.button(ui_name=cbgp.el['button p_add'],section=cbgp.el['section p_add']).click(1)
        cbgp.be.button(ui_name=cbgp.el['button def_apply']).click(4)
        cbgp.waitWaitingDialogInvisiable(10)
        
        self.step.genStep('Wait some time and verify state for this bgp peer is "Established".')
        time.sleep(60)
        cbgp.be.button(ui_name=cbgp.el['button refresh']).click()
        cbgp.waitWaitingDialogInvisiable(30)
        bgp_state = cbgp.tb.data()[0][3]
        assert_equal(bgp_state, 'Established')
        
        self.step.genStep('Verify some routes are learned from the bgp peer in this appliance.')
        time.sleep(30)
        cbgp.be.link(ui_name=cbgp.el['link widget_config_subnet'],section=cbgp.el['text title']).click(1)
        cbgp.waitWaitingDialogInvisiable(120)
        cbgp.be.button(ui_name=cbgp.el['button bgp_learned']).click()
        routes_learned = cbgp.tb.data(columns=[cbgp.be.el['vxoa_conf_routes_tab']['table subnet']])
        assert_equal(int(self.drive_data['routes_num'][0]), len(routes_learned))
        
        self.step.genStep('Enable function "Redistribute learned BGP routes to Ecorg" in appliance "{}".'.format(spa_name))
        cbgp.be.checkbox(ui_name=cbgp.be.el['vxoa_conf_routes_tab']['checkbox def_bgp'], axes='following').set(True)
        cbgp.be.button(ui_name=cbgp.el['button def_apply']).click(4)
        cbgp.waitWaitingDialogInvisiable(10)
        
        spb_name = 'awa-vx2000b'
        self.step.genStep('Open another window and login appliance "{}".'.format(spb_name))
        time.sleep(30)
        app2 = ApMgmGlobals.getApplianceByIndex(spb_name)
        self.app1_win = Sel().getCurrentWindow()
        self.app2_win = Sel().openNewWindow()
        Sel().switchWindow(self.app2_win)
        assert_true(Login(app2).login())
        
        self.step.genStep('Open page "Routes" and verify the routes are received.')
        csn = ConfRoutesTab()
        csn.be.button(ui_name=csn.el['button def_learned']).click(1)
        routes_received = csn.tb.data(columns=[csn.el['table subnet']])
        assert_equal(routes_learned, routes_received)
        
        self.step.genStep('Disable function "Redistribute learned BGP routes to Ecorg" in appliance "{}".'.format(spa_name))
        Sel().switchWindow(self.app1_win)
        cbgp.be.checkbox(ui_name=cbgp.be.el['vxoa_conf_routes_tab']['checkbox def_bgp'], axes='following').set(False)
        cbgp.be.button(ui_name=cbgp.el['button def_apply']).click(4)
        cbgp.waitWaitingDialogInvisiable(10)
        
        self.step.genStep('Verify the routes are deleted from appliance "{}".'.format(spb_name))
        time.sleep(30)
        Sel().switchWindow(self.app2_win)
        csn.be.button(ui_name=csn.el['button refresh']).click(3)
        csn.waitWaitingDialogInvisiable(10)
        routes_received = csn.tb.data()
        assert_equal([], routes_received)
        
    def tearDown(self):
        try:
            self.step.genStep('Disable BGP in appliance.')
            sess = ApplianceSession(self.sps[0])
            sess.execute("no bgp neighbor %s" % self.remote_ip)
            sess.execute("bgp disable")
            sess.close()
            Sel().switchWindow(self.app2_win)
            Logout().logout()
            Sel().switchWindow(self.app1_win)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
