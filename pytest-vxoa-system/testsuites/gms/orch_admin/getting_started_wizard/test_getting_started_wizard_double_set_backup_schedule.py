import pytest
from api.common.gms_dependency import *
import pdb

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.gettingstartedwizard,
    pytest.mark.test_getting_started_wizard_double_set_backup_schedule
]
class TestGettingStartedWizardDoubleSetBackupSchedule(unittest.TestCase):
    """
    Double set backup schedule to cover bug 29923.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.login = Login()
        assert_true(self.login.login())
        self.gsw = GettingStartedWizard()
        self.menu = Menu()
        self.menu.open(self.gsw.menu_nav[0],self.gsw.menu_nav[1])
        time.sleep(5)

    def __setDateTime(self):
        self.step.genStep('Set the time.')
        sel_hour = self.gsw.be.select(ui_name=self.gsw.el['text at'], section=self.sec_schd, num=1)
        sel_min = self.gsw.be.select(ui_name=self.gsw.el['text at'], section=self.sec_schd, num=2)
        at_hour = random.choice(sel_hour.options)
        at_min = random.choice(sel_min.options)
        sel_hour.set(at_hour)
        sel_min.set(at_min)
        self.step.genStep('Open the calendar and set the date.')
        dt_pkr = self.gsw.be.icon(attr=self.gsw.be.el['common_element']['icon datepicker'])
        dt_pkr.click(0.5)
        pkr_sec = self.gsw.be.icon(attr=self.gsw.el['icon date_picker']).xpath
        self.gsw.be.link(ui_name=self.gsw.el['link next_month'], section=pkr_sec).click()
        rday = str(random.randint(1, 28))
        self.gsw.be.link(ui_name=rday, section=pkr_sec).click()
        
        sld_hour = self.gsw.be.icon(attr=self.gsw.el['icon hour_slider'])
        sld_hour_link = self.gsw.be.driver.find_element_by_xpath(sld_hour.xpath[1] + "/a")
        move = self.gsw.be.action_chains
        hour = random.randint(0, 23)
        hour_offset = sld_hour.loc.size['width']*(hour/23.00)
        move.click_and_hold(sld_hour_link).move_by_offset(-sld_hour.loc.size['width'],0).release().perform()
        time.sleep(1)
        move.click_and_hold(sld_hour_link).move_by_offset(hour_offset,0).release().perform()
        time.sleep(1)
        
        sld_min = self.gsw.be.icon(attr=self.gsw.el['icon min_slider'])
        sld_min_link = self.gsw.be.driver.find_element_by_xpath(sld_min.xpath[1] + "/a")
        minu = random.randint(0, 59)
        min_offset = sld_min.loc.size['width']*(minu/59.00)
        move.click_and_hold(sld_min_link).move_by_offset(-sld_min.loc.size['width'],0).release().perform()
        time.sleep(1)
        move.click_and_hold(sld_min_link).move_by_offset(min_offset,0).release().perform()
        time.sleep(1)
        calendar_time = self.gsw.be.inputbox(ui_name=self.gsw.el['inputbox starting_on'], section=self.sec_schd).value
        if at_hour[0] == '0':
            at_hour = at_hour[1]
        return ' at ' + str(at_hour) + ':' + str(at_min) + ' starting ' + calendar_time
        
    def __setVerifyDateTime(self):
        schd_tail = self.__setDateTime()
        schd_str = self.schd_head + schd_tail
        
        self.step.genStep('Click parent window to close the calendar.')
        self.gsw.be.text(ui_name=self.gsw.el['inputbox starting_on'], section=self.sec_schd).click(1)
        
        self.step.genStep('Click Ok and verify the schedule text is right.')
        self.gsw.be.button(ui_name=self.gsw.el['button ok'], section=self.sec_schd_btn).click(0.5)
        real_schd = self.gsw.be.textarea(ui_name=self.gsw.el['text schedule']).value
        assert_equal(schd_str, real_schd)

    def test_gettingStartedWizardDoubleSetBackupSchedule(self):
        weekdays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        seqs = ['First', 'Second', 'Third', 'Fourth']
        self.step.genStep('Switch to backup page of the wizard.')
        email_name = self.drive_data["email"][0]
        for i in range(4):
            i += 1
            time.sleep(1.5)
            self.gsw.be.link(ui_name=self.gsw.be.el['gms_getting_started_wizard']['link next'],section=self.gsw.be.icon(attr=self.gsw.be.el['gms_getting_started_wizard']['icon wizcontainer']).xpath).click(2)
            if i == 3 and self.gsw.be.inputbox(ui_name=self.gsw.be.el['gms_getting_started_wizard_step4']['inputbox email_alarms_to'],section=self.gsw.be.icon(attr=self.gsw.be.el['gms_getting_started_wizard']['icon wizcontainer']).xpath).is_displayed():
                self.gsw.be.inputbox(ui_name=self.gsw.be.el['gms_getting_started_wizard_step4']['inputbox email_alarms_to'],section=self.gsw.be.icon(attr=self.gsw.be.el['gms_getting_started_wizard']['icon wizcontainer']).xpath).set(email_name)
        
        self.step.genStep('Open schedule window to set a daily schedule.')
        add_schd = self.gsw.be.icon(attr=self.gsw.el['icon add_schedule'])
        add_schd.click(1.5)
        self.sec_schd = self.gsw.be.icon(attr=self.gsw.el['icon schedule_dlg']).xpath
        self.gsw.be.text(ui_name=self.gsw.el['text schedule_daily'], section=self.sec_schd).click()
        which_day = random.choice([self.gsw.el['radiobutton every_day'], self.gsw.el['radiobutton every_week_day']])
        self.gsw.be.radiobutton(ui_name=which_day, section=self.sec_schd).click()
        self.schd_head = which_day
        self.sec_schd_btn = self.gsw.be.icon(attr=self.gsw.be.el['common_element']['icon btn_set']).xpath
        self.__setVerifyDateTime()
        
        self.step.genStep('Open schedule window to set a weekly schedule.')
        add_schd.click(1.5)
        self.gsw.be.text(ui_name=self.gsw.el['text schedule_weekly'], section=self.sec_schd).click()
        which_day = random.choice(weekdays)
        self.gsw.be.checkbox(ui_name=which_day, section=self.sec_schd).click()
        self.schd_head = 'Every ' + which_day
        self.__setVerifyDateTime()
        
        self.step.genStep('Open schedule window to set a monthly schedule.')
        add_schd.click(1.5)
        self.gsw.be.text(ui_name=self.gsw.el['text schedule_monthly'], section=self.sec_schd).click()
        which_day = random.choice([self.gsw.el['radiobutton first_day_month'], self.gsw.el['radiobutton last_day_month'], self.gsw.el['radiobutton day_month'], self.gsw.el['radiobutton week_day_month']])
        self.gsw.be.radiobutton(ui_name=which_day, section=self.sec_schd).click()
        if which_day == self.gsw.el['radiobutton day_month']:
            mth_day = str(random.randint(1,31))
            mths = random.choice(['1', '2', '3', '4', '6'])
            self.gsw.be.inputbox(ui_name=which_day, section=self.sec_schd).set(mth_day)
            self.gsw.be.select(ui_name=which_day, section=self.sec_schd, num=1).set(mths)
            self.schd_head = which_day + ' ' + mth_day + ' ' + self.gsw.el['text of_every'] + ' ' + mths + ' ' + self.gsw.el['text months']
        elif which_day == self.gsw.el['radiobutton week_day_month']:
            which_week = random.choice(seqs)
            which_wday = random.choice(weekdays)
            mths = random.choice(['1', '2', '3', '4', '6'])
            self.gsw.be.select(ui_name=which_day, section=self.sec_schd, num=1).set(which_week)
            self.gsw.be.select(ui_name=which_day, section=self.sec_schd, num=2).set(which_wday)
            self.gsw.be.select(ui_name=which_day, section=self.sec_schd, num=3).set(mths)
            self.schd_head = which_week + ' ' + which_wday + ' ' + self.gsw.el['text of_every'] + ' ' + mths + ' ' + self.gsw.el['text months']
        else:
            self.schd_head = which_day
        self.__setVerifyDateTime()
        
        self.step.genStep('Open schedule window to set a yearly schedule.')
        add_schd.click(1.5)
        self.gsw.be.text(ui_name=self.gsw.el['text schedule_yearly'], section=self.sec_schd).click()
        which_day = random.choice([self.gsw.el['radiobutton day_year'], self.gsw.el['radiobutton week_day_year']])
        self.gsw.be.radiobutton(ui_name=which_day, section=self.sec_schd, ignore_hidden=True).click()
        slt_mths = self.gsw.be.select(ui_name=self.gsw.el['radiobutton day_year'], section=self.sec_schd, num=1, ignore_hidden=True)
        ttl_mths = slt_mths.options
        if which_day == self.gsw.el['radiobutton day_year']:
            which_mth = random.choice(ttl_mths)
            mth_day = str(random.randint(1,28))
            slt_mths.set(which_mth)
            self.gsw.be.inputbox(ui_name=which_day, section=self.sec_schd, ignore_hidden=True).set(mth_day)
            self.schd_head = which_day + ' ' + which_mth + ' ' + mth_day
        else:
            which_week = random.choice(seqs)
            which_wday = random.choice(weekdays)
            which_mth = random.choice(ttl_mths)
            self.gsw.be.select(ui_name=which_day, section=self.sec_schd, num=1, ignore_hidden=True).set(which_week)
            self.gsw.be.select(ui_name=which_day, section=self.sec_schd, num=2, ignore_hidden=True).set(which_wday)
            self.gsw.be.select(ui_name=which_day, section=self.sec_schd, num=3, ignore_hidden=True).set(which_mth)
            self.schd_head = which_week + ' ' + which_wday + ' ' + 'of ' + which_mth
        self.__setVerifyDateTime()
        
    def tearDown(self):
        try:
            self.gsw.be.button(ui_name=self.gsw.be.el['common_element']['button close_dialog'],section=self.gsw.el['title getting_started_wizard']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
