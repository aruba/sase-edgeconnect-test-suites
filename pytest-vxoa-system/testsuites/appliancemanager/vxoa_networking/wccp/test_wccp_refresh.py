import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.awart,
    pytest.mark.TestWCCPRefresh
]
class TestWCCPRefresh(unittest.TestCase):
    """
    Verify that Refresh button works correctly.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_WCCPRefresh(self):
        wccp = WCCP()
        self.step.genStep('Add an entry and click on Apply button.')
        wccp.be.button(ui_name=wccp.el['button def_add_sg']).click(1)
        wccp.be.button(ui_name=wccp.el['button def_apply']).click()
        wccp.waitWaitingDialogInvisiable()
        
        self.step.genStep('Click on Refresh button to reset the message. Then wait for 2 minutes.')
        wccp.be.button(ui_name=wccp.el['button def_refresh']).click()
        wccp.waitWaitingDialogInvisiable()
        time.sleep(120)
        
        self.step.genStep('Verify message "%s" is displayed.' % wccp.el['text refresh_2min_msg'])
        assert_true(wccp.be.text(ui_name=wccp.el['text refresh_2min_msg']).is_displayed())
        
        self.step.genStep('Record current settings.')
        o_settings = [wccp.be.checkbox(ui_name=wccp.el['checkbox def_enable_wccp']).value, wccp.tb.data(columns=[wccp.el['table gid'], wccp.el['table admin']])[0]]
        
        self.step.genStep('Make changes to these settings via CLI.')
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        cmd = "wccp %s" % ('disable' if o_settings[0] else "enable")
        self.step.genInfo(cmd)
        self.spsession.execute(cmd)
        cmd = "wccp %s admin %s" % (o_settings[1][0], 'up' if o_settings[1][1]=='down' else 'down')
        self.step.genInfo(cmd)
        self.spsession.execute(cmd)
        self.spsession.close()
        
        self.step.genStep('Click on Refresh button and verify the changes are updated.')
        wccp.be.button(ui_name=wccp.el['button def_refresh']).click()
        wccp.waitWaitingDialogInvisiable()
        assert_equal(wccp.be.checkbox(ui_name=wccp.el['checkbox def_enable_wccp']).value, not o_settings[0])
        assert_true(wccp.tb.data(columns=wccp.el['table admin'])[0][0] != o_settings[1][1])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
