import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.monqos,
    pytest.mark.TestMonQoSRefreshTrafficClass
]
class TestMonQoSRefreshTrafficClass(unittest.TestCase):
    """
    sel-663:Verify the "Refresh" button works correctly with Traffic Class view.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_monQoSRefreshTrafficClass(self):
        self.step.genStep('Verify flow table is empty.')
        cf = CurrentFlows()
        
        self.step.genStep('Configure QoS policies, add a new rule, set Traffic Class with a random value.')
        self.qos = QoS()
        self.qos.tb.delete()
        self.qos.be.button(ui_name=self.qos.el['button def_add_entry']).click()
        exp_tc = self.qos.tb.set(row=1, value={self.qos.el['table hdr_tc']:''})[self.qos.el['table hdr_tc']]
        self.qos.be.button(ui_name=self.qos.el['button def_apply']).click()
        self.qos.waitWaitingDialogInvisiable()
        
        self.step.genStep('Clear all Traffic Class data using CLI.')
        spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        clearTraffic(spsession)
        spsession.close()
        
        self.step.genStep('Navigate to Monitoring - QoS page.')
        self.page = MonQoS()
        self.page.be.button(ui_name=self.page.el['button def_tc']).click()
        self.page.waitWaitingDialogInvisiable()
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click()
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep('Generate ICMP flow.')
        self.tgs = createAllTgInfos()
        pinging(self.tgs[0], self.tgs[1])
        
        self.step.genStep('Wait for 2 minutes.')
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click()
        self.page.waitWaitingDialogInvisiable()
        time.sleep(120)
        
        self.step.genStep('Verify refresh message is changed to "Refreshed 2 mins".')
        assert_true(self.page.be.text(ui_name=self.page.el['text 2min_refresh_msg']).is_displayed())
        
        self.step.genStep('Click on "Refresh" button.')
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click()
        self.page.waitWaitingDialogInvisiable()

        time.sleep(2)
        self.step.genStep('Verify entries with traffic class "%s" are displayed.' % exp_tc)
        act_ent = self.page.tc_tb.data(self.page.el['table tc_tc'])
        exp_ent = [exp_tc]
        self.step.genInfo('Exp: %s, act: %s.' % (exp_ent, act_ent))
        assert_true(exp_ent in act_ent)
        
    def tearDown(self):
        try:
            pingAbort(self.tgs[0])
            clearAllTgInfos(self.tgs)
            self.qos.menu.select()
            self.qos.tb.delete()
            self.qos.be.button(ui_name=self.qos.el['button def_apply']).click()
            self.qos.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
