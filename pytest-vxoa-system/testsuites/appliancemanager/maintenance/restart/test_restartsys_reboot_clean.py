import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.restartsys,
    pytest.mark.TestRestartSysRebootClean
]
class TestRestartSysRebootClean(unittest.TestCase):
    """
    Verify "Reboot Clean" button functions correctly.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.spssession = ApplianceSession(ApMgmGlobals.getAppliance())
    
    def test_RestartSysRebootClean(self):
        restart = Restart()
        self.step.genStep('Click on "%s" button.' % restart.el['button def_reboot_clean'])
        restart.be.button(ui_name=restart.el['button def_reboot_clean']).click(1)
        self.step.genStep('Verify confirm dialog is displayed. Text "%s" is displayed in it.' % restart.el['text reboot_clean_warn'])
        assert_true(restart.be.text(ui_name=restart.el['text reboot_clean_warn'], section=restart.be.icon(attr=restart.el['icon confirm'], ignore_hidden=True).xpath).is_displayed())
        self.step.genStep('Click on "%s" button.' % restart.el['button cancel'])
        restart.be.button(ui_name=restart.el['button cancel'], section=restart.be.icon(attr=restart.el['icon confirm'], ignore_hidden=True).xpath).click(1)
        self.step.genStep('Verify the appliance is not rebooted.')
        assert_false(session.waitForAppliancesToReboot([self.spssession], unreachableTimeout=60))
        
        self.step.genStep('Click on "%s" button again.' % restart.el['button def_reboot_clean'])
        restart.be.button(ui_name=restart.el['button def_reboot_clean']).click(1)
        self.step.genStep('Verify confirm dialog is displayed. Text "%s" is displayed in it.' % restart.el['text reboot_clean_warn'])
        assert_true(restart.be.text(ui_name=restart.el['text reboot_clean_warn'], section=restart.be.icon(attr=restart.el['icon confirm'], ignore_hidden=True).xpath).is_displayed())
        self.step.genStep('Click on "%s" button.' % restart.el['button def_reboot_clean'])
        restart.be.button(ui_name=restart.el['button def_reboot_clean'], section=restart.be.icon(attr=restart.el['icon confirm'], ignore_hidden=True).xpath).click(1)
        self.step.genStep('Verify dialog "%s" is displayed.' % restart.el['text reboot_dialog'])
        assert_true(restart.be.text(ui_name=restart.el['text reboot_dialog']).is_displayed())
        self.step.genStep('Verify the appliance is rebooted and finally getting up.')
        assert_true(session.waitForAppliancesToReboot([self.spssession]))
        time.sleep(30)
        
    def tearDown(self):
        try:
            if not self.spssession.reachable():
                session.waitForAppliancesToReboot([self.spssession])
                time.sleep(30)
            self.spssession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
