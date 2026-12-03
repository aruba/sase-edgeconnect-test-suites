import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.ipsla,
    pytest.mark.test_ipsla_refresh
]
class TestIpslaRefresh(unittest.TestCase):
    """
    VXOA-28223: Verify monitor user can not apply any changes to IP SLA page.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = ConfIpsla()
        self.cmds = self.drive_data['cmds']
        self.rule = self.drive_data['cmd_rule']
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        
    def test_ipsla_refresh(self):
        self.step.genStep('Verify refresh label is blank.')
        assert_equal(self.page.be.icon(attr=self.page.el['icon update_time']).text, '')
        
        self.step.genStep('Create IP SLA Rule via CLI.')
        list(map(lambda x: self.spsession.execute(x), self.cmds))
        
        self.step.genStep('Wait for 2 minutes.')
        time.sleep(120)
        
        self.step.genStep('Verify refresh label is changed to "2 mins".')
        assert_equal(self.page.be.icon(attr=self.page.el['icon update_time']).text, '2 mins')
        
        self.step.genStep('Click on button Refresh.')
        self.page.be.button(ui_name=self.page.el['button refresh']).click()
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify refresh label is changed to blank.')
        assert_equal(self.page.be.icon(attr=self.page.el['icon update_time']).text, '')
        
        self.step.genStep('Verify new rule is displayed: %s.' % self.rule)
        assert_true(self.rule in self.page.tb.data(columns=[self.page.el['table hdr_edit'], self.page.el['table hdr_up_stats'], self.page.el['table hdr_down_stats'], ''], included=False))
        
    def tearDown(self):
        try:
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply']).click()
            self.page.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.close()
            Sel().quit()
