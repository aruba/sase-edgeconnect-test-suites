import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.schedule_qosmap_activation,
    pytest.mark.TestSqaAdd
]
class TestSqaAdd(unittest.TestCase):
    """
    sel-682:Verify "Add" button works correctly.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ScheduleQA()
        self.sjt = ScheduledJobsTab()
        app = ApMgmGlobals.getAppliance()
        self.tree = DynaTree()
        self.tree.select("%s (%s)" % (app['mgmt_addr'], app['name'].upper()))
        self.menu = Menu()
        self.spsession = ApplianceSession(app)
    
    def __scheduleQAs(self):
        self.page.tb2.set(row=1, value={self.page.el['table tb2_map']:'map1'})
        sec = self.page.tb2.select(row=1, column=self.page.el['table tb2_schedule'])['xpath']
        self.page.be.icon(attr=self.page.el['icon schedule_link'], section=sec).click(2)
        self.page.be.button(ui_name=self.page.el['button ok']).click(1)
        
        self.page.tb2.set(row=1, value={self.page.el['table tb2_map']:self.name1})
        sec = self.page.tb2.select(row=1, column=self.page.el['table tb2_schedule'])['xpath']
        self.page.be.icon(attr=self.page.el['icon schedule_link'], section=sec).click(2)
        self.page.be.button(ui_name=self.page.el['button ok']).click(1)
        
        assert_true(self.page.be.button(ui_name=self.page.el['button def_add']).is_enabled())
        
        self.page.be.button(ui_name=self.page.el['button def_add']).click()
        self.page.tb2.set(value={self.page.el['table tb2_map']:self.name2})
        sec = self.page.tb2.select(column=self.page.el['table tb2_schedule'])['xpath']
        self.page.be.icon(attr=self.page.el['icon schedule_link'], section=sec).click(2)
        self.page.be.button(ui_name=self.page.el['button ok']).click(1)
    
    def test_SqaAdd(self):
        self.step.genStep('Clear all "%s" jobs.' % self.sjt.el['text qosmap_activation'])
        self.menu.open(self.sjt.menu_nav[0], self.sjt.menu_nav[1])
        self.sjt.delJobs(self.sjt.el['text qosmap_activation'])
        
        self.step.genStep('Configure appliance with a new qosmap using CLI.')
        self.name1 = genRandomChar('alphabet', 8)
        self.name2 = genRandomChar('alphabet', 8)
        createQosmap(self.spsession, self.name1)
        createQosmap(self.spsession, self.name2)
        
        self.step.genStep('Open the dialog.')
        self.menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        
        self.step.genStep('Verify no error is displayed.')
        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        assert_false(msg_bar.is_displayed())
        
        self.step.genStep('Verify buttons "%s" and "%s" are disabled.' % (self.page.el['button def_add'], self.page.el['button def_schedule_qosmap']))
        assert_false(self.page.be.button(ui_name=self.page.el['button def_add']).is_enabled())
        assert_false(self.page.be.button(ui_name=self.page.el['button def_schedule_qosmap']).is_enabled())
        
        self.step.genStep('Click on "Add" button to add an entry and schedule jobs.')
        self.__scheduleQAs()
        assert_equal(len(self.page.tb2.data()), 3)
        
        self.step.genStep("Verify button %s is enabled and click on it." % self.page.el['button def_schedule_qosmap'])
        assert_true(self.page.be.button(ui_name=self.page.el['button def_schedule_qosmap']).is_enabled())
        self.page.be.button(ui_name=self.page.el['button def_schedule_qosmap']).click(2)
        
        self.step.genStep('Verify message "%s" is displayed.' % self.page.el['text schedule_message'])
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.page.el['text schedule_message'])
        
        self.step.genStep('Click on Refresh button.')
        self.sjt.be.button(ui_name=self.sjt.el['button def_refresh']).click()
        self.sjt.waitProgressBarInvisiable()
        
        self.step.genStep('Verify 3 "%s" jobs are generated.' % self.sjt.el['text qosmap_activation'])
        self.sjt.be.inputbox(ui_name=self.sjt.el['inputbox search']).set(self.sjt.el['text qosmap_activation'])
        assert_equal(len(self.sjt.tb.data()), 3)
        
        self.step.genStep('Clear all "%s" jobs.' % self.sjt.el['text qosmap_activation'])
        self.sjt.delJobs(self.sjt.el['text qosmap_activation'])
        
        self.step.genStep('Re-open the dialog.')
        self.menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        
        self.step.genStep('Verify 2 default entries are displayed.')
        assert_equal(len(self.page.tb2.data()), 2)
        
        self.step.genStep('Add and then delete the entry, schedule jobs.')
        self.__scheduleQAs()
        self.page.tb2.delete()
        self.page.be.button(ui_name=self.page.el['button def_schedule_qosmap']).click(2)
        
        self.step.genStep('Verify message "%s" is displayed.' % self.page.el['text schedule_message'])
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.page.el['text schedule_message'])
        
        self.step.genStep('Click on Refresh button.')
        self.sjt.be.button(ui_name=self.sjt.el['button def_refresh']).click()
        self.sjt.waitProgressBarInvisiable()
        
        self.step.genStep('Verify only 2 "%s" jobs are generated.' % self.sjt.el['text qosmap_activation'])
        self.sjt.be.inputbox(ui_name=self.sjt.el['inputbox search']).set(self.sjt.el['text qosmap_activation'])
        assert_equal(len(self.sjt.tb.data()), 2)
        
        self.step.genStep('Clear all "%s" jobs.' % self.sjt.el['text qosmap_activation'])
        self.sjt.delJobs(self.sjt.el['text qosmap_activation'])
        
    def tearDown(self):
        try:
            restoreQosmap(self.spsession)
            self.spsession.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
