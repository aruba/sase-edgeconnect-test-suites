import pytest
from api.common.gms_dependency import *
from datetime import datetime,timedelta

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.schedule_qosmap_activation,
    pytest.mark.TestSqaWithDifferentSettings
]
class TestSqaWithDifferentSettings(unittest.TestCase):
    """
    sel-683:Verify qosmap activation jobs can be scheduled sussessfully with different settings
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ScheduleQA()
        self.sjt = ScheduledJobsTab()
        self.hisjob = ScheduledJobsTab(False)
        self.app = ApMgmGlobals.getAppliance()
        self.tree = DynaTree()
        self.tree.select("%s (%s)" % (self.app['mgmt_addr'], self.app['name'].upper()))
        self.menu = Menu()
        self.spsession = ApplianceSession(self.app)
    
    def test_SqaWithDifferentSettings(self):
        self.step.genStep('Configure appliance with a new qosmap using CLI.')
        name = genRandomChar('alphabet', 8)
        createQosmap(self.spsession, name)
        
        self.step.genStep('Open the dialog.')
        self.menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        
        self.step.genStep('Configure a job with different settings.')
        #Schedule default qosmap map1
        self.page.tb2.set(row=1, value={self.page.el['table tb2_map']:'map1'})
        sec = self.page.tb2.select(row=1, column=self.page.el['table tb2_schedule'])['xpath']
        self.page.be.icon(attr=self.page.el['icon schedule_link'], section=sec).click(2)
        self.page.be.button(ui_name=self.page.el['button ok']).click(1)
        
        #Schedule new qosmap
        #Set description, reclassify
        #Schedule to run in 3 minutes, the frequency is one day
        values = self.page.tb2.set(row=1, value={self.page.el['table tb2_map']:name, self.page.el['table tb2_desc']:name, self.page.el['table tb2_reclassify']:random.choice([True, False])})
        sec = self.page.tb2.select(row=1, column=self.page.el['table tb2_schedule'])['xpath']
        self.page.be.icon(attr=self.page.el['icon schedule_link'], section=sec).click(2)
        self.page.be.radiobutton(ui_name=self.page.el['radiobutton widget_daily_every_day']).set()
        raw_time = self.page.be.inputbox(ui_name=self.page.el['inputbox widget_starting_on']).value.split()[1]
        raw_time1 = datetime.strptime(raw_time, "%H:%M") + timedelta(minutes=3)
        hour = str(raw_time1.hour) if raw_time1.hour>9 else "0"+str(raw_time1.hour)
        minute = str(raw_time1.minute) if raw_time1.minute>9 else "0"+str(raw_time1.minute)
        self.page.be.select(ui_name=self.page.el['select widget_at']).set(hour)
        self.page.be.select(ui_name=self.page.el['select widget_at'], num=2).set(minute)
        self.page.be.button(ui_name=self.page.el['button ok']).click(1)

        sqa_tb = self.page.tb2.data(columns=[self.page.el['table tb2_map'], self.page.el['table tb2_schedule']])
        values[self.page.el['table tb2_schedule']] = [x for x in sqa_tb if x[0] == name][0][1].replace("Edit", "")
        
        self.step.genInfo('Values: %s.' % values)
        
        self.step.genStep('Click on "%s" button.' % self.page.el['button def_schedule_qosmap'])
        self.page.be.button(ui_name=self.page.el['button def_schedule_qosmap']).click(2)
        
        self.step.genStep('Verify msg "%s" is displayed.' % self.page.el['text schedule_message'])
        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.page.el['text schedule_message'])
        
        self.step.genStep('Verify the corresponding scheduled qosmap activation job is generated in "Scheduled Jobs" tab.')
        self.menu.open(self.sjt.menu_nav[0], self.sjt.menu_nav[1])
        self.sjt.be.button(ui_name=self.sjt.el['button def_refresh']).click()
        self.sjt.waitProgressBarInvisiable()
        self.sjt.be.inputbox(ui_name=self.sjt.el['inputbox search']).set(values[self.page.el['table tb2_desc']])
        qosmap_job = self.sjt.tb.data('', False)
        assert_equal(len(qosmap_job), 1)
        
        self.step.genStep('Verify the job details are correct.')
        #Calculate the Next Run time(exp_nrt), also the Next Run time(exp_nrt2) after the job runs once
        nrt = values[self.page.el['table tb2_schedule']].split()
        t1 = datetime.strptime(nrt[3], "%H:%M")
        t2 = datetime.strptime(nrt[6], "%H:%M")
        t3 = datetime.strftime(datetime.strptime(nrt[5], "%d-%b-%y")+timedelta(days=1), "%d-%b-%y")
        t4 = datetime.strftime(datetime.strptime(nrt[5], "%d-%b-%y")+timedelta(days=2), "%d-%b-%y")
        nrt3 = "%s:%s" % (hour, minute)
        exp_nrt = "%s %s %s" % (nrt[5] if t1 > t2 else t3, nrt3, nrt[-1])
        exp_nrt2 = "%s %s %s" % (t3 if t1 > t2 else t4, nrt3, nrt[-1])
        exp_job = [self.sjt.el['text qosmap_activation'], "%s(%s)" % (self.app['mgmt_addr'],
                   self.app['name'].upper()),
                   values[self.page.el['table tb2_desc']], 
                   values[self.page.el['table tb2_schedule']],
                   '',
                   exp_nrt,
                   '']
        self.step.genInfo('Exp job: %s, act job: %s.' % (exp_job, qosmap_job[0]))
        assert_equal(exp_job, qosmap_job[0])
        
        self.step.genStep('Wait for 3 minutes and refresh the page.')
        time.sleep(180)
        self.sjt.be.button(ui_name=self.sjt.el['button def_refresh']).click()
        self.sjt.waitProgressBarInvisiable()
        
        self.step.genStep('Verify the job is completed and the details are correct.')
        self.sjt.be.inputbox(ui_name=self.sjt.el['inputbox search']).set(values[self.page.el['table tb2_desc']])
        qosmap_job = self.sjt.tb.data('', False)[0]
        exp_job[4], exp_job[6] = exp_job[5], self.sjt.el['text completed_qosmap_activation'] % (name, self.app['name'].upper()) + ((" " + self.sjt.el['text reclassify'] % self.app['name'].upper()) if values[self.page.el['table tb2_reclassify']] else '')
        exp_job[5] = exp_nrt2
        self.step.genInfo('Exp job: %s, act job: %s.' % (exp_job, qosmap_job))
        assert_equal(exp_job, qosmap_job)
        
        self.step.genStep('Clear all "%s" jobs.' % self.sjt.el['text qosmap_activation'])
        self.sjt.delJobs(self.sjt.el['text qosmap_activation'])
        
        self.step.genStep('Verify corresponding job is also generated in Historical Jobs tab.')
        self.sjt.be.button(ui_name=self.sjt.el['button def_historical_jobs']).click()
        self.sjt.waitProgressBarInvisiable()
        self.sjt.be.inputbox(ui_name=self.sjt.el['inputbox search']).set(values[self.page.el['table tb2_desc']])
        qosmap_job = self.hisjob.tb.data(self.hisjob.el['table hdr_hj_dura'], False)
        assert_equal(len(qosmap_job), 1)
        
        self.step.genStep('Verify job details are correct.')
        exp_job = [exp_job[0], exp_job[1], exp_job[2], exp_job[4], exp_job[6]]
        self.step.genInfo('Exp job: %s, act job: %s.' % (exp_job, qosmap_job[0]))
        assert_equal(exp_job, qosmap_job[0])
        
        self.step.genStep('Verify qosmap "%s" is activated.' % name)
        assert_true(getQosmapActiveStat(self.spsession)[name])
        
    def tearDown(self):
        try:
            restoreQosmap(self.spsession)
            self.spsession.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
