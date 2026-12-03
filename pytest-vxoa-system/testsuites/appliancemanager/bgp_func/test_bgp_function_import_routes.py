import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.bgp_function,
    pytest.mark.test_bgp_function_import_routes
]
class TestBgpFunctionImportRoutes(unittest.TestCase):
    """
    VXOA-30377:Verify function "Enable Imports" in BGP peer can works well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        ApMgmGlobals.APPLIANCE = ApMgmGlobals.getApplianceByIndex(self.drive_data['test_apps'][0])
        assert_true(Login().login())
        
    def test_BgpFunctionImportRoutes(self):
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
        
        self.step.genStep('Verify some routes are learned from the bgp peer in this appliance.')
        time.sleep(70)
        cbgp.be.link(ui_name=cbgp.el['link widget_config_subnet'],section=cbgp.el['text title']).click(1)
        cbgp.waitWaitingDialogInvisiable(120)
        cbgp.be.button(ui_name=cbgp.el['button bgp_learned']).click()
        routes_learned = cbgp.tb.data(columns=[cbgp.be.el['vxoa_conf_routes_tab']['table subnet']])
        assert_equal(int(self.drive_data['routes_num'][0]), len(routes_learned))
        
        self.step.genStep('Disable function "Eanble imports" of this BGP peer.')
        cbgp.be.link(ui_name=cbgp.el['link config_bgp'],section=cbgp.el['link widget_config_subnet']).click(1)
        cbgp.waitWaitingDialogInvisiable(120)
        cbgp.tb.select(row=1, column=cbgp.el['table edit'], click=3)
        cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_enable_import'],section=cbgp.el['section update_nei'],axes='following').set(False)
        cbgp.be.button(ui_name=cbgp.el['button update']).click(1)
        cbgp.be.button(ui_name=cbgp.el['button def_apply']).click(4)
        cbgp.waitWaitingDialogInvisiable(10)
        
        self.step.genStep('Verify "State" of this BGP peer is "Admined Down".')
        cbgp.be.button(ui_name=cbgp.el['button refresh']).click(1)
        assert_equal('No', cbgp.tb.data(columns=[cbgp.el['table enable_import']])[0][0])

        self.step.genStep('Verify these routes are deleted in this appliance.')
        time.sleep(30)
        cbgp.be.link(ui_name=cbgp.el['link widget_config_subnet'],section=cbgp.el['text title']).click(1)
        cbgp.waitWaitingDialogInvisiable(120)
        cbgp.be.button(ui_name=cbgp.el['button bgp_learned']).click()
        routes_learned = cbgp.tb.data(columns=[cbgp.be.el['vxoa_conf_routes_tab']['table subnet']])
        assert_equal(0, len(routes_learned))
        
        self.step.genStep('Verify value "Number of subnets learned" in "BGP State Details" is right.')
        cbgp.be.link(ui_name=cbgp.el['link config_bgp'],section=cbgp.el['link widget_config_subnet']).click(1)
        cbgp.waitWaitingDialogInvisiable(120)
        cbgp.be.icon(attr=cbgp.el['icon bgp_state_detail']).click(1)
        detail_text = cbgp.be.icon(attr=cbgp.el['icon view_bgp_detail']).text
        cbgp.be.button(ui_name=cbgp.el['button p_close'],section=cbgp.el['text title_bsd']).click()
        match_str = '.*?{} (\d+)'.format(cbgp.el['text number_learned'])
        num_learned = re.match(match_str, detail_text, re.S).group(1)
        assert_equal('0', num_learned)
        
        self.step.genStep('Enable function "Eanble imports" of this BGP peer.')
        cbgp.tb.select(row=1, column=cbgp.el['table edit'], click=3)
        cbgp.be.checkbox(ui_name=cbgp.el['checkbox p_enable_import'],section=cbgp.el['section update_nei'],axes='following').set(True)
        cbgp.be.button(ui_name=cbgp.el['button update']).click(1)
        cbgp.be.button(ui_name=cbgp.el['button def_apply']).click(4)
        cbgp.waitWaitingDialogInvisiable(10)
        
        self.step.genStep('Verify value "Number of subnets learned" in "BGP State Details" is right.')
        time.sleep(30)
        cbgp.be.button(ui_name=cbgp.el['button refresh']).click(1)
        cbgp.waitWaitingDialogInvisiable(10)
        cbgp.be.icon(attr=cbgp.el['icon bgp_state_detail']).click(1)
        detail_text = cbgp.be.icon(attr=cbgp.el['icon view_bgp_detail']).text
        cbgp.be.button(ui_name=cbgp.el['button p_close'],section=cbgp.el['text title_bsd']).click()
        num_learned = re.match(match_str, detail_text, re.S).group(1)
        assert_equal(str(int(self.drive_data['routes_num'][0])+1), num_learned)

        self.step.genStep('Verify "State" of this BGP peer is "Admined Down".')
        cbgp.be.button(ui_name=cbgp.el['button refresh']).click(1)
        assert_equal('Yes', cbgp.tb.data(columns=[cbgp.el['table enable_import']])[0][0])
        
    def tearDown(self):
        try:
            self.step.genStep('Disable BGP in appliance.')
            sess = ApplianceSession(self.sps[0])
            sess.execute("no bgp neighbor %s" % self.remote_ip)
            sess.execute("bgp disable")
            sess.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
