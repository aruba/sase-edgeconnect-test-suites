import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.shapertab,
    pytest.mark.test_shapertab_recalc
]
class TestShaperTabRecalc(unittest.TestCase):
    """
    GMS-12286: Verify setting "Recalc on IF State Changes" can be changed through GMS.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_shapertab_recalc(self):
        self.step.genStep('Open shaper page.')
        report = ShaperTab()
        report.vel = report.be.el['vxoa_conf_shaper']
        menu = Menu()
        time.sleep(20)
        menu.open(report.menu_nav[0], report.menu_nav[1])
        
        self.step.genStep('Click edit icon to open setting dialog of appliance A.')
        report.tb.select(1, report.el['table edit'], click=1)
        report.waitWaitingDialogInvisiable(60)
        
        self.step.genStep('Set option "{}" to true and apply.'.format(report.vel['checkbox recalc_of_if']))
        edit_section = report.be.icon(attr=report.be.el['common_element']['icon edit_dialog'], attr_partial=False).xpath
        time.sleep(5)
        report.be.checkbox(ui_name=report.vel['checkbox recalc_of_if'], section=edit_section, ignore_hidden=True).set(True)
        report.be.button(ui_name=report.vel['button apply'], section=edit_section).click(1)
        report.waitWaitingDialogInvisiable(60)
        
        self.step.genStep('Verify this value is set successfully by checking rest url.')
        assert_equal(getShaperByRestURL()['wan']['dyn_bw_enable'], True)
        
        self.step.genStep('Verify value of "{}" is updated in GMS for appliance A.'.format(report.vel['checkbox recalc_of_if']))
        tb_dt = report.tb.data()
        for dt in tb_dt[0:10]:
            assert_equal('Yes',dt[4])
        for dt in tb_dt[10:]:
            assert_equal('No',dt[4])
            
        self.step.genStep('Click edit icon to open setting dialog of appliance A.')
        report.tb.select(1, report.el['table edit'], click=1)
        report.waitWaitingDialogInvisiable(60)
        
        self.step.genStep('Set option "{}" to false and apply.'.format(report.vel['checkbox recalc_of_if']))
        edit_section = report.be.icon(attr=report.be.el['common_element']['icon edit_dialog'], attr_partial=False).xpath
        time.sleep(5)
        report.be.checkbox(ui_name=report.vel['checkbox recalc_of_if'], section=edit_section, ignore_hidden=True).set(False)
        report.be.button(ui_name=report.vel['button apply'], section=edit_section).click(1)
        report.waitWaitingDialogInvisiable(60)
        
        self.step.genStep('Verify this value is set successfully by checking rest url.')
        assert_equal(getShaperByRestURL()['wan']['dyn_bw_enable'], False)
        
        self.step.genStep('Verify value of "{}" is updated in GMS for appliance A.'.format(report.vel['checkbox recalc_of_if']))
        tb_dt = report.tb.data()
        for dt in tb_dt:
            assert_equal('No',dt[4])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
