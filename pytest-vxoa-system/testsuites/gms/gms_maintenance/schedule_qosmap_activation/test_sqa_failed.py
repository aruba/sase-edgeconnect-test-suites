import pytest
from api.common.gms_dependency import *
from datetime import datetime,timedelta

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.schedule_qosmap_activation,
    pytest.mark.TestSqaFailed
]
class TestSqaFailed(unittest.TestCase):
    """
    sel-686:Verify qosmap activation job is failed to run when the qosmap is deleted.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ScheduleQA()
        self.sjt = ScheduledJobsTab()
        self.app = app = ApMgmGlobals.getAppliance()
        self.tree = DynaTree()
        self.tree.select("%s (%s)" % (app['mgmt_addr'], app['name'].upper()))
        self.menu = Menu()
        self.spsession = ApplianceSession(app)
        self.qosmap_activation_fmt = '%Y-%m-%d %H:%M'
        
    def test_SqaFailed(self):
        self.step.genStep('Configure appliance with a new qosmap using CLI.')
        name = genRandomChar('alphabet', 8)
        createQosmap(self.spsession, name)
        states = getQosmapActiveStat(self.spsession)
        orig_active = [x for x in list(states.keys()) if states[x]]
        
        self.step.genStep('Open the dialog.')
        self.menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        
        self.step.genStep('Schedule the job to run in 3 minutes.')
        self.page.tb2.set(row=1, value={self.page.el['table tb2_map']:'map1'})
        sec = self.page.tb2.select(row=1, column=self.page.el['table tb2_schedule'])['xpath']
        self.page.be.icon(attr=self.page.el['icon schedule_link'], section=sec).click(2)
        self.page.be.button(ui_name=self.page.el['button ok']).click(1)
        
        self.page.tb2.set(row=1, value={self.page.el['table tb2_map']:name, self.page.el['table tb2_desc']:name})
        sec = self.page.tb2.select(row=1, column=self.page.el['table tb2_schedule'])['xpath']
        self.page.be.icon(attr=self.page.el['icon schedule_link'], section=sec).click(2)
        raw_time = self.page.be.inputbox(ui_name=self.page.el['inputbox widget_starting_on']).value.split()[1]
        raw_time1 = datetime.strptime(raw_time, "%H:%M") + timedelta(minutes=3)
        self.page.be.select(ui_name=self.page.el['select widget_at']).set(str(raw_time1.hour) if raw_time1.hour>9 else "0"+str(raw_time1.hour))
        self.page.be.select(ui_name=self.page.el['select widget_at'], num=2).set(str(raw_time1.minute) if raw_time1.minute>9 else "0"+str(raw_time1.minute))
        self.page.be.button(ui_name=self.page.el['button ok']).click(1)
        
        self.step.genStep('Click on "%s" button.' % self.page.el['button def_schedule_qosmap'])
        self.page.be.button(ui_name=self.page.el['button def_schedule_qosmap']).click(2)
        
        self.step.genStep('Verify message "%s" is displayed.' % self.page.el['text schedule_message'])
        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.page.el['text schedule_message'])
        
        self.step.genStep('Delete qosmap "%s".' % name)
        self.spsession.execute('no qos-map %s' % name)
        assert_true(name not in list(getQosmapActiveStat(self.spsession).keys()))
        
        self.step.genStep('Open tab "%s".' % self.sjt.menu_nav[1])
        self.menu.open(self.sjt.menu_nav[0], self.sjt.menu_nav[1])
        
        self.step.genStep('Wait for 3 minutes and click on Refresh button.')
        time.sleep(180)
        self.sjt.be.button(ui_name=self.sjt.el['button def_refresh']).click()
        self.sjt.waitProgressBarInvisiable()
        
        self.step.genStep('Verify the job is failed for reason: %s.' % self.sjt.el['text failed_qosmap_deleted'])
        self.sjt.be.inputbox(ui_name=self.sjt.el['inputbox search']).set(name)
        assert_equal(self.sjt.tb.data(columns=self.sjt.el['table status'])[0][0], self.sjt.el['text failed_qosmap_deleted'] % (name, self.app['name'].upper()))
        
        self.step.genStep('Clear all "%s" jobs.' % self.sjt.el['text qosmap_activation'])
        self.sjt.delJobs(self.sjt.el['text qosmap_activation'])
            
        self.step.genStep('Verify corresponding job is displayed in Historical Jobs tab.')
        self.sjt.be.button(ui_name=self.sjt.el['button def_historical_jobs']).click()
        self.sjt.waitProgressBarInvisiable()
        self.sjt.be.inputbox(ui_name=self.sjt.el['inputbox search']).set(name)
        assert_equal(self.sjt.tb.data(columns=self.sjt.el['table status'])[0][0], self.sjt.el['text failed_qosmap_deleted'] % (name, self.app['name'].upper()))
        
        self.step.genStep('Verify the active map is not changed.')
        states = getQosmapActiveStat(self.spsession)
        curr_active = [x for x in list(states.keys()) if states[x]]
        self.step.genInfo('Orig: %s, curr: %s.' % (orig_active, curr_active))
        assert_equal(orig_active, curr_active)
        
    def tearDown(self):
        try:
            restoreQosmap(self.spsession)
            self.spsession.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
