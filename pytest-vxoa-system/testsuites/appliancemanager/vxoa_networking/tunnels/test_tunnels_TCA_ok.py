import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.tunnels,
    pytest.mark.test_conf_tunnels_TCA_ok
]
class TestThresholdCrossingAlertsOk(unittest.TestCase):
    """
    Verify functionality of 'ok' button in Tunnels TCA
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.systca = Thresholdcrossingalerts()
        sps = GmsTestGlobals().getTestbed().SPs()
        spsessions = [ApplianceSession(x) for x in sps]
        resetTunnel(spsessions, sps)
        self.page = ConfTunnels()
        time.sleep(2)
        
    def test_thresholdCrossingAlertsOk(self):
        tunn_table = self.page.tb.data()
        tunnel_name = tunn_table[0][1]
        self.page.be.icon(attr=self.page.el['icon tca'], attr_partial=False).click(2)
        
        self.tca_table = self.page.tb(table=self.page.el['section tca'])
        tca_data = self.tca_table.data()
        
        rest_systca = applianceGet(RestURL.TCA_SYSTEM, 'no')
        rest_systca_data = self.systca.parseTCARest(rest_systca)
        
        self.step.genStep("Verify the status of 'ok' button before changes")
        assert_false(self.page.be.button(ui_name=self.page.el['button ok']).is_enabled())
        
        self.record_before = [x for x in tca_data if self.page.el['text utilization']  in x]
        
        self.step.genStep("Change settings and verify the status of 'ok' button has been changed")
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
        assert_true(self.page.be.button(ui_name=self.page.el['button ok']).is_enabled())
        
        self.step.genStep('Click ok button. and then click apply button, message:%s is displayed' % self.page.el['text save_successful_msg'])
        self.page.be.button(ui_name=self.page.el['button ok']).click()

        self.step.genStep("Verify the data has been changed in UI")
        time.sleep(5)
        self.page.be.icon(attr=self.page.el['icon tca'], attr_partial=False).click(2)
        exp_table = self.tca_table.data()
        record_after = [[self.page.el['text utilization'],str(rr)+"%",str(fr)+"%",rt,True,str(fr)+"%",str(rr)+"%",rt,True]]
        assert_true(assertModified(tca_data, exp_table, self.record_before, record_after))
        
        self.step.genStep("Verify the data equals to rest data")
        rest1 = applianceGet(RestURL.TCA_TUNNEL, 'no')
        tunnel_rest = applianceGet(RestURL.TUNNELS, 'no')
        rest_data = self.page.parseTunnelsTCARest(rest1,tunnel_name)
        assert_true(assertRecordsEqual(exp_table, rest_data))

        self.step.genStep("Verify the System TCA (Configuration -> TCA) are not changed.")
        rest_systca_2 = applianceGet(RestURL.TCA_SYSTEM, 'no')
        rest_systca_data_2 = self.systca.parseTCARest(rest_systca_2)
        assert_true(assertRecordsEqual(rest_systca_data, rest_systca_data_2))

        """
        self.record_before===[[u'utilization', u'20%', u'20%', u'3', True, u'20%', u'20%', u'3', True]]
        """
        self.page.be.button(ui_name=self.page.el['button resettodefault']).click(4)
        self.page.be.button(ui_name=self.page.el['button ok']).click(4)

    def tearDown(self):
        try:

            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
    
