import pytest
from api.common.gms_apmgm_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.flowsTC_10
]
class TestFlowsFilterTraffic(unittest.TestCase):
    """
    Verify the filter Traffic works correctly
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginAp().login())
        self.ap_route = RouteAp()
        self.ap_route.tb.delete()
        self.ap_route.be.button(ui_name=self.ap_route.ens['button add_rule']).click()
        tunnels = self.ap_route.getTunnelList()
        tunnel_name = [x for x in tunnels if self.drive_data["route_policy_tcp"][1] in x][0]
        tcp_entry = {self.ap_route.el['table hdr_dest']: tunnel_name, self.ap_route.el['table hdr_match_criteria']: 'Protocol tcp'}
        self.ap_route.tb.set(value=tcp_entry)
        self.ap_route.be.button(ui_name=self.ap_route.ens['button apply']).click()
        self.ap_route.waitWaitingDialogInvisiable()
        self.ap_route.saveChanges()
        self.ap_window = Sel().getCurrentWindow()
        self.gms_window = Sel().openNewWindow()
        Sel().switchWindow(self.gms_window)
        
        assert_true(LoginGms().login())
        self.gms_ft = FlowsTabGms()
        gms_menu = MenuGms()
        gms_tabnav = TabNavGms()
        gms_menu.open(self.gms_ft.menu_nav[0], self.gms_ft.menu_nav[1])
        gms_tabnav.switch(self.gms_ft.el['text tab_name'])
        gms_tree = DynaTreeGms()
        gms_tree.select(gms_tree.el['link tree_root'])
        
        self.traf_opts = self.gms_ft.be.select(ui_name=self.gms_ft.el['select def_traffic']).options
        self.step.genInfo("Traffic List: %s" % self.traf_opts)
        self.tunnel_opts = list(self.drive_data['tunnel_list'])
        self.tunnel_opts.append(tunnel_name)
        
    def __modRoutePolicy(self, tunnel):
        """
        Modify Tunnel in Route Policy and go back to Current Flows
        tunnel: tunnel_name
        """
        self.step.genStep("Route Policy: change Tunnel to '%s'" % tunnel)
        Sel().switchWindow(self.ap_window)
        self.ap_route.tb.select(row='10', column=self.ap_route.be.el['vxoa_conf_route_policy']['table hdr_prio'])
        tcp_entry = {self.ap_route.be.el['vxoa_conf_route_policy']['table hdr_dest']: tunnel}
        self.ap_route.tb.set(value=tcp_entry)
        self.ap_route.be.button(ui_name=self.ap_route.ens['button apply']).click()
        self.ap_route.waitWaitingDialogInvisiable()
        self.ap_route.saveChanges()
        Sel().switchWindow(self.gms_window)
    
    def __verifyFltTraffic(self, exp_num):
        """
        Verify the number of flow is displayed correctly when different Traffic filters are applied
        exp_num: a list, number of entry displayed in the table
        e.g.[Optimized Traffic,Policy Drop,Pass Through,Pass Through Unshaped]
        """
        for i in range(len(exp_num)):
            self.step.genStep("Current Flows: apply Traffic filter '%s'" % self.traf_opts[i])
            self.gms_ft.be.select(ui_name=self.gms_ft.el['select def_traffic']).set(self.traf_opts[i])
            if self.traf_opts[i] == 'Tunnel':
                sec_xp = self.gms_ft.be.icon(attr=self.gms_ft.el['icon tunnel_list']).xpath
                self.gms_ft.be.inputbox(ui_name=self.gms_ft.el['inputbox tunnel'], section=sec_xp).set(self.tunnel_name)
            self.step.genInfo("%s entry should be displayed" % exp_num[i])
            assert_true(self.gms_ft.verifyCurrFlowsCount(expected=exp_num[i]))
        
    def test_FlowsFilterTraffic(self):
        self.step.genInfo("Verify the table is empty")
        assert_true(self.gms_ft.verifyCurrFlowsCount())
        self.step.genInfo("Generate a TCP flow")
        self.tgs_info = createAllTgInfos()
        self.tga = self.tgs_info[0]
        self.tgb = self.tgs_info[1]
        sshLogin(self.tga, self.tgb)
        
        #<tunnel>
        this_app = ApMgmGlobals.getAppliance()['name'].upper()
        other_app = ApMgmGlobals.getOtherAppliance()['name'].upper()
        self.tunnel_name = other_app + '/gms_' + other_app + '_' + this_app
        self.__verifyFltTraffic([2,1,0,0,0])
        abortSshLogin(self.tga)
        
        #[pass-through]
        self.__modRoutePolicy(self.tunnel_opts[0])
        assert_true(self.gms_ft.verifyCurrFlowsCount())
        sshLogin(self.tga, self.tgb)
        self.__verifyFltTraffic([2,0,0,2,0])
        abortSshLogin(self.tga)
        
        #[pass-through-unshaped]
        self.__modRoutePolicy(self.tunnel_opts[1])
        assert_true(self.gms_ft.verifyCurrFlowsCount())
        sshLogin(self.tga, self.tgb)
        self.__verifyFltTraffic([2,0,0,1,1])
        abortSshLogin(self.tga)
        
        #[drop]
        self.__modRoutePolicy(self.tunnel_opts[2])
        assert_true(self.gms_ft.verifyCurrFlowsCount())
        sshLogin(self.tga, self.tgb)
        self.__verifyFltTraffic([1,0,1,0,0])
        abortSshLogin(self.tga)
        
    def tearDown(self):
        try:
            self.step.genStep("Stop the flows")
            clearAllTgInfos(self.tgs_info)
            restoreFlowsFilters()
            LogoutGms().logout()
            Sel().switchWindow(self.ap_window)
            self.ap_route.tb.delete()
            self.ap_route.be.button(ui_name=self.ap_route.ens['button apply']).click()
            self.ap_route.waitWaitingDialogInvisiable()
            self.ap_route.saveChanges()
            LogoutAp().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
