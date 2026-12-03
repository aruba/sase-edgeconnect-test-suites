import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.config_routestab,
    pytest.mark.test_config_routestab_check_diff_situation
]
class TestConfigRoutesTabCheckDiffSituation(unittest.TestCase):
    """
    Vxoa-41740:   Check the Auto routes on Source and Target Appliance in different situation
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_config_routestab_check_diff_situation(self):
        resetTunnel()
        app1 = ApMgmGlobals().getAppliance()
        app2 = ApMgmGlobals.getOtherAppliance()
        app1_name = app1['name'].upper()
        time.sleep(50)
        self.page = ConfRoutesTab()
        self.step.genStep("get the original data about metric and then change")
        ch_metric =random.randint(0,106)
        self.page.be.checkbox(ui_name=self.page.el['checkbox def_auto_subnet']).set(True)
        self.page.be.checkbox(ui_name=self.page.el['checkbox def_add_local']).set(True)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_metric']).set(ch_metric)
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(5)
        self.page.be.button(ui_name=self.page.el['button refresh']).click(5)

        self.page.be.inputbox(ui_name=self.page.el['inputbox def_search'], section=self.page.be.icon(attr=self.page.el['icon search'],ignore_hidden=True)).set('Ecorg, BGP')
        self.subnet_name = self.page.tb.data(columns=[self.page.el['table subnet']],included = True)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_search'], section=self.page.be.icon(attr=self.page.el['icon search'],ignore_hidden=True)).set('BGP')
        original_app_data = self.page.tb.data(columns=[self.page.el['table subnet'],self.page.el['table adver_peers'],self.page.el['table type']],included=True)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_search'], section=self.page.be.icon(attr=self.page.el['icon search'],ignore_hidden=True)).set('')
        self.step.genInfo("get subnet name:%s" % self.subnet_name)
        
        self.step.genStep("switch to appliance b and check the column")
        self.app1_win = Sel().getCurrentWindow()
        self.app2_win = Sel().openNewWindow()
        Sel().switchWindow(self.app2_win)
        assert_true(Login(app2).login())
        self.page2 = ConfRoutesTab()
        self.step.genStep("switch to appliance b and enable advertise local LAN / WAN subnets")
        self.page2.be.checkbox(ui_name=self.page2.el['checkbox def_add_local']).set(True)
        self.page2.be.checkbox(ui_name=self.page2.el['checkbox def_auto_subnet']).set(True)
        self.page2.be.button(ui_name=self.page2.el['button def_apply']).click(5)
        self.page2.scrollPage('home')
        self.page2.be.button(ui_name=self.page2.el['button refresh']).click(5)
        self.page2.be.button(ui_name=self.page2.el['button def_all']).click(1)
        expect_data = 'SP: %s' % app1_name
        cmd_data = self.page2.tb.data(columns=[self.page2.el['table subnet'],self.page2.el['table adver_peers'],self.page2.el['table type']],included=True)

        self.page2.be.button(ui_name=self.page2.el['button def_learned']).click(1)
        learn_data = self.page2.tb.data(columns=[self.page.el['table subnet'],self.page2.el['table adver_peers'],self.page2.el['table type']],included=True)
        for mi in range(0,len(self.subnet_name)):
            for t in self.subnet_name[mi]:
                assert_true([t,'BGP, OSPF',expect_data] in learn_data)
                assert_true([t,'BGP, OSPF',expect_data] in cmd_data)

        Sel().switchWindow(self.app1_win)
        self.step.genStep("switch to appliance a and disable the subnet")
        self.page.be.checkbox(ui_name=self.page.el['checkbox def_auto_subnet']).set(False)
        assert_true(self.page.be.text(ui_name=self.page.el['text no_subnet']).is_displayed())
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(5)

        self.step.genStep("switch to appliance b and chech the results after disable the subnet in appliance a ")
        Sel().switchWindow(self.app2_win)
        self.page2.be.button(ui_name=self.page2.el['button refresh']).click(5)
        self.page2.be.button(ui_name=self.page2.el['button def_all']).click(1)
        change_data = self.page2.tb.data(columns=[self.page2.el['table adver_peers'],self.page2.el['table type']],included=True)
        assert_true(["BGP, OSPF",expect_data] not in change_data)
        self.page2.be.button(ui_name=self.page2.el['button def_learned']).click(1)
        empty_data = self.page2.tb.data(columns=[self.page.el['table subnet'],self.page2.el['table adver_peers'],self.page2.el['table type']],included=True)
        assert_equal([],empty_data)
        
        self.step.genStep("switch to appliance a and disable advertise local LAN / WAN subnets")
        Sel().switchWindow(self.app1_win)
        time.sleep(20)
        self.page.be.checkbox(ui_name=self.page.el['checkbox def_add_local']).set(False)
        self.page.be.checkbox(ui_name=self.page.el['checkbox def_auto_subnet']).set(False)
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(5)
        lan_data = self.page.tb.data(columns=[self.page.el['table subnet'],self.page.el['table adver_peers'],self.page.el['table type']],included=True)
        assert_not_equal(lan_data,original_app_data)
        assert_true(['Ecorg, BGP, OSPF'] not in self.page.tb.data(columns=self.page.el['table adver_peers']))
        
        self.step.genStep("switch to appliance b and chech the results after disable the local LAN / WAN subnets")
        Sel().switchWindow(self.app2_win)
        self.page2.be.button(ui_name=self.page2.el['button refresh']).click(5)
        self.page2.be.button(ui_name=self.page2.el['button def_all']).click(1)
        second_without_data = self.page2.tb.data(columns=[self.page2.el['table adver_peers'],self.page2.el['table type']],included=True)
        assert_true(["BGP, OSPF",expect_data] not in second_without_data)
        self.page2.be.button(ui_name=self.page2.el['button def_learned']).click(1)
        second_empty_data = self.page2.tb.data(columns=[self.page.el['table subnet'],self.page2.el['table adver_peers'],self.page2.el['table type']],included=True)
        assert_equal([],second_empty_data)
        
    def tearDown(self):
        try:
            Sel().switchWindow(self.app1_win)
            self.page.be.checkbox(ui_name=self.page.el['checkbox def_auto_subnet']).set(True)
            self.page.be.checkbox(ui_name=self.page.el['checkbox def_add_local']).set(False)
            self.page.be.button(ui_name=self.page.el['button def_apply']).click(1)
            Logout().logout()
            Sel().switchWindow(self.app2_win)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        

        
        
   
