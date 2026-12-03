import pytest
from api.common.gms_apmgm_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.test_flows_filter_flow_categories
]
class TestFlowsFilterFLowCategories(unittest.TestCase):
    """
    Verify the filter Flow Categories works correctly
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginAp().login())
        self.ap_windows = [Sel().getCurrentWindow()]
        self.ap_windows.append(Sel().openNewWindow())
        Sel().switchWindow(self.ap_windows[-1])
        assert_true(LoginAp(ApMgmGlobals.getOtherAppliance()).login())
        
        self.gms_window = Sel().openNewWindow()
        Sel().switchWindow(self.gms_window)
        assert_true(LoginGms().login())
        self.gms_ft = FlowsTabGms()
        MenuGms().open(self.gms_ft.menu_nav[0], self.gms_ft.menu_nav[1])
        TabNavGms().switch(self.gms_ft.el['text tab_name'])
        tree = DynaTreeGms()
        apps = tree.getAppliances()
        tree.select(apps[0])
        tree.select(apps[1])
        
        self.tgs_info = createAllTgInfos()
        self.tga = self.tgs_info[0]
        self.tgb = self.tgs_info[1]
        
        #self.fc_links = [self.gms_ft.el['button def_all'], self.gms_ft.el['button def_pass_through'], self.gms_ft.el['button def_asy'], self.gms_ft.el['button def_stale']]
        self.fc_links = [self.gms_ft.el['button def_stale'], self.gms_ft.el['button def_asy'], self.gms_ft.el['button def_pass_through'], self.gms_ft.el['button def_all']]
        
    def __verifyFlowsCount(self, count):
        for n,link in enumerate(self.fc_links):
            self.step.genInfo("Click on '%s' link under Flow Categories" % link)
            self.gms_ft.be.button(ui_name=link).click()
            self.gms_ft.waitProgressBarInvisiable()
            self.step.genInfo("Flows count for '%s' link should be %s" % (link, count[n]))
            assert_true(self.gms_ft.verifyCurrFlowsCount(interval=1,loops=30,expected=int(count[n])))
            fca_count = self.gms_ft.getFlowCategoriesCount()
            assert_true(int(fca_count[link]) >= count[n])
            self.step.genInfo("Displayed and Matched count should be %s." % count[n])
            assert_true(int(fca_count['Displayed']) >= count[n])
            assert_true(int(fca_count['Matched']) >= count[n])
        self.gms_ft.be.button(ui_name=self.fc_links[-1]).click()
        
    def test_FlowsFilterFlowCategories(self):
        self.step.genStep("Configure Route Policies, set Destination with [pass-through] for icmp flow on both appliances.")
        for n,win in enumerate(self.ap_windows):
            Sel().switchWindow(win)
            self.ap_route = RouteAp()
            self.ap_route.tb.delete()
            icmp_entry = {self.ap_route.el['table hdr_dest']: self.drive_data["route_policy_icmp"][1], self.ap_route.el['table hdr_match_criteria']: 'Protocol icmp'}
            self.step.genStep("SP%s: Add a new rule for icmp flow: %s." % (n, icmp_entry))
            self.ap_route.be.button(ui_name=self.ap_route.ens['button add_rule']).click()
            tunnels = self.ap_route.getTunnelList()
            self.ap_route.tb.set(value=icmp_entry)
            self.step.genStep("Apply changes.")
            self.ap_route.be.button(ui_name=self.ap_route.ens['button apply']).click()
            self.ap_route.waitWaitingDialogInvisiable()
        
        self.step.genInfo("Verify the flow table is empty.")
        Sel().switchWindow(self.gms_window)
        assert_true(self.gms_ft.verifyCurrFlowsCount(3,5,0))
        self.step.genStep("Generate 1 ICMP flow.")
        pinging(self.tga, self.tgb)
        assert_true(self.gms_ft.verifyCurrFlowsCount(3,5,2))
        
        self.step.genStep("Verify flow count 'Pass-Through' is updated.")
        #self.__verifyFlowsCount([2, 2, 0, 0])
        self.__verifyFlowsCount([0,0,2,2])
        
        self.step.genStep("Configure Route Policies, set Destination for tcp flow with [pass-through] on one side appliance, tunnel on another side.")
        for n,win in enumerate(self.ap_windows):
            Sel().switchWindow(win)
            tunnels = self.ap_route.getTunnelList(other_app='no' if not n else 'yes')
            tunnel_name = [x for x in tunnels if self.drive_data["route_policy_tcp"][1] in x][0]
            tcp_entry = {self.ap_route.el['table hdr_dest']: tunnel_name if n==1 else self.drive_data["route_policy_tcp"][2], self.ap_route.el['table hdr_match_criteria']: 'Protocol tcp'}
            self.step.genInfo("SP%s: Add a new rule for tcp flow: %s." % (n, tcp_entry))
            self.ap_route.be.button(ui_name=self.ap_route.ens['button add_rule']).click()
            self.ap_route.tb.set(value=tcp_entry)
            self.step.genInfo("Apply changes.")
            self.ap_route.be.button(ui_name=self.ap_route.ens['button apply']).click()
            self.ap_route.waitWaitingDialogInvisiable()
        
        self.step.genStep("Generate 1 TCP flow.")
        Sel().switchWindow(self.gms_window)
        sendTrafficsOnPortsByIperf(self.tga, self.tgb, ['21'])
        assert_true(self.gms_ft.verifyCurrFlowsCount(3,5,4))
        
        self.step.genStep("Verify flow count 'Asymmetric' is updated.")
        #self.__verifyFlowsCount([4, 4, 2, 0])
        self.__verifyFlowsCount([0,2,4,4])
        
        self.step.genStep("Modify Route Policies, keep flows running, set Destination for tcp flow with [pass-through] on the other side appliance.")
        tcp_entry = {self.ap_route.el['table hdr_dest']: self.drive_data["route_policy_tcp"][2]}
        for n,win in enumerate(self.ap_windows):
            Sel().switchWindow(win)
            self.ap_route.tb.set(row='20', value=tcp_entry)
            self.step.genInfo("Apply changes.")
            self.ap_route.be.button(ui_name=self.ap_route.ens['button apply']).click()
            self.ap_route.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify flow count 'Stale' is updated.")
        Sel().switchWindow(self.gms_window)
        assert_true(self.gms_ft.verifyCurrFlowsCount(3,5,4))
        #self.__verifyFlowsCount([4, 4, 2, 1])
        self.__verifyFlowsCount([0,0,4,4])
            
    def tearDown(self):
        try:
            self.step.genStep("Stop the flows")
            abortSendTrafficsByIperf(self.tga, self.tgb)
            pingAbort(self.tga)
            clearAllTgInfos(self.tgs_info)
            restoreFlowsFilters()
            LogoutGms().logout()
            for n,win in enumerate(self.ap_windows):
                Sel().switchWindow(win)
                self.ap_route.tb.delete()
                self.ap_route.be.button(ui_name=self.ap_route.ens['button apply']).click()
                self.ap_route.waitWaitingDialogInvisiable()
                self.ap_route.saveChanges()
                LogoutAp().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
