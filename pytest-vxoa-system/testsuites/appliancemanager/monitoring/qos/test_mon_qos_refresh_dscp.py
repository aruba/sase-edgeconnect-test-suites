import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.monqos,
    pytest.mark.test_mon_qos_refresh_dscp
]
class TestMonQoSRefreshDSCP(unittest.TestCase):
    """
    sel-662:Verify the "Refresh" button works correctly with DSCP view.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = MonQoS()
    
    def test_monQoSRefreshDSCP(self):
        self.step.genStep('Clear all DSCP data using CLI.')
        spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        clearTraffic(spsession)
        time.sleep(15)
        
        self.step.genStep('Verify dscp table is empty.')
        self.page.be.button(ui_name=self.page.el['button def_dscp']).click()
        self.page.waitWaitingDialogInvisiable()
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click()
        self.page.waitWaitingDialogInvisiable()
        assert_false(self.page.dscp_tb.data())
        
        self.step.genStep('Generate ICMP flow with command "ping -Q 224 <ip>".')
        self.tgs = createAllTgInfos()
        pinging(self.tgs[0], self.tgs[1], self.drive_data['ping_params'][0])
        
        self.step.genStep('Wait for 2 minutes.')
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click()
        self.page.waitWaitingDialogInvisiable()
        time.sleep(120)
        
        self.step.genStep('Verify refresh message is changed to "Refreshed 2 mins ".')
        assert_true(self.page.be.text(ui_name=self.page.el['text 2min_refresh_msg']).is_displayed())
        
        self.step.genStep('Click on "Refresh" button.')
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click()
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify entries with DSCP "cs7" are displayed.')
        act_ent = self.page.dscp_tb.data(self.page.el['table dscp_dscp'])
        exp_ent = [self.drive_data['dscp'][0]]
        assert_true(exp_ent in act_ent)
        
    def tearDown(self):
        try:
            pingAbort(self.tgs[0])
            clearAllTgInfos(self.tgs)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
