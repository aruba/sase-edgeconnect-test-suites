import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgshaper,
    pytest.mark.test_TgShaperMonitor,
    pytest.mark.userrole
]
class TestTestTgShaperMonitor(unittest.TestCase):
    """
    Verify monitor user can not change shaper setting.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data['monitor_user'][0], self.drive_data['monitor_user'][1]))
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def test_TestTgShaperMonitor(self):
        self.el = el = self.tg.be.el['gms_templates_shaper']
        self.temp = self.tg.el['link tn_shaper']
        self.step.genStep("Switch to '%s'." % self.temp)
        self.tg.switchTemplate(self.temp)
        
        self.step.genStep("Change max bandwidth of wan.")
        sec_outbd = self.tg.be.icon(attr=el['icon cmn_block'], num=2).xpath
        entry = [None,genRandomChar("alphabet",6),str(random.randint(1,10)),str(random.randint(0,100)),str(random.randint(1,10000)),str(random.randint(0,100)),str(random.randint(0,1000000)),str(random.randint(0,4000000000))]
        self.tg.tb.set(row=1, value=entry)
        
        self.step.genStep('Save it and verify err message for do not have sufficient privileges is showing.')
        sec_btn_ctn = self.tg.be.icon(attr=self.tg.be.el['gms_templates']['icon tmp_btn_grp']).xpath
        self.tg.be.button(ui_name=self.tg.be.el['gms_templates']['button save'], section=sec_btn_ctn).click(1)
        assert_true(self.tg.be.text(ui_name=el['text err_mon_user']).is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
