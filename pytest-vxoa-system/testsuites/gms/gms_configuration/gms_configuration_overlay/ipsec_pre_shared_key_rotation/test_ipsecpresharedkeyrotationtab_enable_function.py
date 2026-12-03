import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.ipsec_pre_shared_key_rotation,
    pytest.mark.test_IpsecPresharedKeyRotationtab_enable_function
]
class TestIpsecPresharedKeyRotationtabEnableFunction(unittest.TestCase):
    """
    Verify Ipsec Preshared KeyRotationtab enable shedule function
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()      
        self.report = IpsecPresharedKeyRotationtab()
        self.sb = ScheduledJobsTab()
        
    def test_IpsecPresharedKeyRotationtabEnableFunction(self):
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
        self.report.be.checkbox(ui_name=self.report.el['checkbox enable']).set(True)
        self.step.genStep("click edit ,click weekly and choose one of day to shedule")
        self.report.be.link(ui_name=self.report.el['link edit'],section=self.report.be.icon(attr=self.report.el['icon dialog']).xpath).click(1)
        dlg_two = self.report.be.icon(attr=self.report.el['icon mi_dialog'], num=2).xpath
        self.dlg_one = self.report.be.icon(attr=self.report.el['icon mi_dialog'], num=1).xpath
        self.report.be.button(ui_name=self.report.el['button wi_weekly'],section=dlg_two).click(1)
        
        week_day =random.choice(list(self.report.be.dict_filter(self.report.el, ['widget_weekly']).values()))
        self.report.be.checkbox(ui_name=week_day,section=dlg_two).set(True)
        self.report.be.button(ui_name=self.report.el['button ok'],section=dlg_two).click(1)
        sch_job =[[self.report.be.textarea(ui_name=self.report.el['textarea period'],section=self.report.be.icon(attr=self.report.el['icon dialog']).xpath).value]]
        self.report.be.button(ui_name=self.report.el['button save'], section=self.dlg_one).click(2)

        self.step.genStep("open the schedulejobstab page and get the information ")
        self.menu.open(self.sb.menu_nav[0],self.sb.menu_nav[1])
        self.sb.be.button(ui_name=self.sb.el['button def_refresh']).click(2)
        
        text_num = "IPsec Pre-shared Key Rotation"
        self.search_column = self.sb.el['table job']
        self.step.genStep('Input key "%s" in "%s" field.' % (text_num, self.sb.el['inputbox search']))
        self.sb.be.inputbox(ui_name=self.sb.el['inputbox search'],section =self.search_column).set(text_num)
        
        self.step.genStep("compare the schedule in ipsec preshared key rotationtab page with Schedule&report job page")
        result_data = self.sb.tb.data(columns=[self.sb.el['table schedule']])
        
        self.step.genInfo('schedule job: %s, result_data job is : %s.' % (sch_job, result_data))
        
        assert_equal(sch_job, result_data)
        
    def tearDown(self):
        try:
            self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
            self.report.be.checkbox(ui_name=self.report.el['checkbox enable']).set(False)
            self.report.be.button(ui_name=self.report.el['button save'], section=self.dlg_one).click(2)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
