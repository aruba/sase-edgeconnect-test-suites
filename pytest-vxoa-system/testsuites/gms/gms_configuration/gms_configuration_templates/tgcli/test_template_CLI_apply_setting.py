import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgcli,
    pytest.mark.test_template_groups_cli_apply_setting,
    pytest.mark.sanity_test
]
class TestTemplateGroupsCLIApplySetting(unittest.TestCase):
    """
    Verify the applying function of CLI in Template Group.
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg = TemplateGroups()
        self.tree = DynaTree()
        menu = Menu()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
    
    def test_TemplateGroupsCLIApplySetting(self):
        self.els = self.tg.be.el['gms_templates_cli']
        self.tgels = self.tg.be.el['gms_templates']
        
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        
        self.step.genStep("Switch to '%s' template" % self.tgels["link tn_cli"])
        self.tg.switchTemplate(self.tgels["link tn_cli"])
        
        self.step.genStep("Change Settings")
        self.com = 'show ip \n show version concise'
        self.com_list =['show ip','show version concise']
        self.tg.be.textarea(ui_name=self.els['textarea clicommands']).set(self.com)
        
        self.step.genStep("Select two appliance")
        self.tree.select(self.tree.el['link tree_root'])
        sp1 = ApMgmGlobals.getAppliance()
        self.sp1_name = sp1['name'].upper()
        sp2 = ApMgmGlobals.getOtherAppliance()
        self.sp2_name = sp2['name'].upper()

        self.step.genStep("Apply the template %s, get the applicance result from CLI" % self.tgels["link tn_cli"])
        self.panel = self.tg.be.icon(attr=self.tgels['icon temp_control_panel']).xpath
        self.tg.selectTemplates(self.tgels["link tn_cli"])
        self.tg.be.button(ui_name=self.tgels['button save'], section=self.panel).click(1)
        self.tg.waitWaitingDialogInvisiable()
        self.tg.be.button(ui_name=self.tgels['button apply_templates'], section=self.panel).click(5)
        self.tg.be.button(ui_name=self.tgels['button apply']).click(1)
        self.tg.waitProgressBarInvisiable(30)
        self.tg.be.icon(attr=self.els['icon status_message'], section=self.sp1_name).click(2)
        status_msg_1 = self.tg.be.icon(attr=self.els['icon cli_value'], section=self.com_list[0], num=1).text
        status_msg_2 = self.tg.be.icon(attr=self.els['icon cli_value'], section=self.com_list[1], num=2).text
        self.step.genInfo("status_msg_1 ==== %s" % status_msg_1)
        self.step.genInfo("status_msg_2 ==== %s" % status_msg_2)
        result_app1 = [self.com_list[0],status_msg_1,self.com_list[1],status_msg_2]
        
        self.tg.be.icon(attr=self.els['icon close_section']).click(2)
        self.tg.be.icon(attr=self.els['icon status_message'], section=self.sp2_name).click(2)
        status_msg_3 = self.tg.be.icon(attr=self.els['icon cli_value'], section=self.com_list[0], num=1).text
        status_msg_4 = self.tg.be.icon(attr=self.els['icon cli_value'], section=self.com_list[1], num=2).text
        self.step.genInfo("status_msg_3 ==== %s" % status_msg_3)
        self.step.genInfo("status_msg_4 ==== %s" % status_msg_4)
        result_app2 = [self.com_list[0],status_msg_3,self.com_list[1],status_msg_4]
        self.tg.be.icon(attr=self.els['icon close_section']).click(2)
        self.tg.be.button(ui_name=self.tgels['button close']).click()
        
        self.step.genStep("login to the appliance, execute command,get the result")
        spsessions = ApplianceSession(sp1)
        cli_msg_1 = spsessions.execute(self.com_list[0]).split('\r\r\n')[1]
        cli_msg_2 = spsessions.execute(self.com_list[1]).split('\r\r\n')[1]
        cli_app1 = [self.com_list[0],cli_msg_1,self.com_list[1],cli_msg_2]
        self.step.genInfo("cli_msg_1 ==== %s" % cli_msg_1)
        self.step.genInfo("cli_msg_2 ==== %s" % cli_msg_2)
        spsessions.close()
        
        spsessions = ApplianceSession(sp2)
        cli_msg_3 = spsessions.execute(self.com_list[0]).split('\r\r\n')[1]
        cli_msg_4 = spsessions.execute(self.com_list[1]).split('\r\r\n')[1]
        cli_app2 = [self.com_list[0],cli_msg_3,self.com_list[1],cli_msg_4]
        self.step.genInfo("cli_msg_3 ==== %s" % cli_msg_3)
        self.step.genInfo("cli_msg_4 ==== %s" % cli_msg_4)
        spsessions.close()
        
        self.step.genStep("Verify the values in UI equals to the values in CLI")
        self.step.genInfo("cli_app1 ==== %s" % cli_app1)
        self.step.genInfo("result_app1 ==== %s" % result_app1)
        assert_true(cli_app1,result_app1)
        
        self.step.genInfo("cli_app2 ==== %s" % cli_app2)
        self.step.genInfo("result_app2 ==== %s" % result_app2)
        assert_true(cli_app2,result_app2)
        
    def tearDown(self):
        try:
            self.step.genStep("Delete the new template group(%s)." % self.groupname)
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
