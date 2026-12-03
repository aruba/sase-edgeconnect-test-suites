import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.schedule_qosmap_activation,
    pytest.mark.TestSqaUserRole,
    pytest.mark.userrole
]
class TestSqaUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Schedule Qosmap Activation
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.login = Login()
        self.page = ScheduleQA()
        self.sjt = ScheduledJobsTab()
        self.tree = DynaTree()
        self.menu = Menu()
        self.app = ApMgmGlobals.getAppliance()
        self.spsession = ApplianceSession(self.app)
        self.init_el = self.page.be.el['initialization']
        
    def __verify(self, user):
        assert_true(self.login.login(user,user))
        self.tree.select("%s (%s)" % (self.app['mgmt_addr'], self.app['name'].upper()))
        self.menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        if user == self.init_el['text mon_user']:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.page.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.page.be.text(ui_name=self.page.be.el['common_element']['text no_permission_dialog']).is_displayed())
            self.page.be.button(ui_name=self.page.be.el['common_element']['button no_permission_dialog_close']).click(1)
            Logout().logout()
        else:
            self.step.genStep("Verify that the '%s' user can open the setting page and schedule jobs." % self.page.be.el['gms_user_management']['text role_net_mgmt'])
            desc = genRandomChar('alphabet', 8)
            self.page.tb2.set(row=1, value={self.page.el['table tb2_desc']:desc})
            sec = self.page.tb2.select(row=1, column=self.page.el['table tb2_schedule'])['xpath']
            self.page.be.icon(attr=self.page.el['icon schedule_link'], section=sec).click(2)
            self.page.be.button(ui_name=self.page.el['button ok']).click(1)
            sec = self.page.tb2.select(row=1, column=self.page.el['table tb2_schedule'])['xpath']
            self.page.be.icon(attr=self.page.el['icon schedule_link'], section=sec).click(2)
            self.page.be.button(ui_name=self.page.el['button ok']).click(1)
            self.page.be.button(ui_name=self.page.el['button def_schedule_qosmap']).click(2)
            self.step.genStep("Open '%s' tab." % self.sjt.menu_nav[1])
            self.menu.open(self.sjt.menu_nav[0], self.sjt.menu_nav[1])
            self.step.genStep('Verify scheduled job is generated.')
            self.sjt.be.inputbox(ui_name=self.sjt.el['inputbox search']).set(desc)
            assert_true(self.sjt.tb.data())
            self.step.genStep('Clear all "%s" jobs.' % self.sjt.el['text qosmap_activation'])
            self.sjt.delJobs(self.sjt.el['text qosmap_activation'])
            
    def test_SqaUserRole(self):
        self.step.genStep('Configure appliance with a new qosmap using CLI.')
        createQosmap(self.spsession, genRandomChar('alphabet', 8))
        
        self.step.genStep("Login GMS via '%s' user." % self.page.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.page.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            restoreQosmap(self.spsession)
            self.spsession.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
