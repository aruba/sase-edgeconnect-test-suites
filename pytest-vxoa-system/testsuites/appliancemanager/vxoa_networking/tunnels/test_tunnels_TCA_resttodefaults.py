import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.tunnels,
    pytest.mark.test_conf_tunnels_TCA_resettodefaults
]
class TestThresholdCrossingAlertsApply(unittest.TestCase):
    """
    Verify functionality of 'Reset to defaults' button in Tunnels TCA
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        sps = GmsTestGlobals().getTestbed().SPs()
        spsessions = [ApplianceSession(x) for x in sps]
        resetTunnel(spsessions, sps)
        assert_true(Login().login())
        self.page = ConfTunnels()
        time.sleep(2)
        
    def test_tunnelsTCAResetToDefault(self):
        tunn_table = self.page.tb.data()
        tunnelname = tunn_table[0][1]
        self.page.be.icon(attr=self.page.el['icon tca'], attr_partial=False).click(2)
        
        self.step.genStep("Reset the data to default, get the default data")
        if self.page.be.button(ui_name=self.page.el['button resettodefault']).is_enabled():
            self.page.be.button(ui_name=self.page.el['button resettodefault']).click()
        
        self.tca_table = self.page.tb(table=self.page.el['section tca'])
        tca_data = self.tca_table.data()
        self.record_before = [x for x in tca_data if self.page.el['text utilization']  in x]
        
        self.step.genStep("Change settings")
        #fc=rr fc >fr > rc --> rr >fr > rc
        rt = str(random.randint(1,100))
        fr = str(random.randint(1,50))
        rr = str(random.randint(50,100))
        self.entry_val_orig = {self.page.el['table tca_hdr_rising_raise']: rr,
                                self.page.el['table tca_hdr_rising_clear']: fr,
                                self.page.el['table tca_hdr_rising_times_to_trigger']: rt,
                                self.page.el['table tca_hdr_rising_enabled']: True,
                                self.page.el['table tca_hdr_falling_raise']: fr,
                                self.page.el['table tca_hdr_falling_clear']: rr,
                                self.page.el['table tca_hdr_falling_times_to_trigger']: rt,
                                self.page.el['table tca_hdr_falling_enabled']: True}
        self.tca_table.set(row=self.page.el['text utilization'], value=self.entry_val_orig)
        assert_true(self.page.be.button(ui_name=self.page.el['button resettodefault']).is_enabled())
        
        self.step.genStep('Click ok button. and then click apply button')
        self.page.be.button(ui_name=self.page.el['button ok']).click()
        
        self.step.genStep("Verify the data has been changed in UI")
        time.sleep(10)
        self.page.be.icon(attr=self.page.el['icon tca'], attr_partial=False).click(10)
        exp_table = self.tca_table.data()
        record_after = [[self.page.el['text utilization'],str(rr)+"%",str(fr)+"%",rt,True,str(fr)+"%",str(rr)+"%",rt,True]]
        assert_true(assertModified(tca_data, exp_table, self.record_before, record_after))
        
        self.step.genStep("Verify the data equal to rest data")
        time.sleep(10)
        rest1 = applianceGet(RestURL.TCA_TUNNEL, 'no')
        rest_data = self.page.parseTunnelsTCARest(rest1,tunnelname)
        assert_true(assertRecordsEqual(exp_table, rest_data))
        
        self.step.genStep("Click the button 'reset to defaults'")
        self.page.be.button(ui_name=self.page.el['button resettodefault']).click()
        self.page.be.button(ui_name=self.page.el['button ok']).click()
        
        self.step.genStep("Verify the data doesn't change in UI")
        time.sleep(5)
        self.page.be.icon(attr=self.page.el['icon tca'], attr_partial=False).click(2)
        exp_default_table = self.tca_table.data()
        assert_true(assertRecordsEqual(tca_data, exp_default_table))
        
        self.step.genStep("Verify the data equals to rest default data")
        rest1 = applianceGet(RestURL.TCA_TUNNEL, 'no')
        rest_default_data = self.page.parseTunnelsTCADefaultRest(rest1)
        assert_true(assertRecordsEqual(exp_default_table, rest_default_data))
        
    def tearDown(self):
        try:
            #self.page.be.button(ui_name=self.page.el['button close'], section=self.page.el['icon tca']).click(2)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
    
