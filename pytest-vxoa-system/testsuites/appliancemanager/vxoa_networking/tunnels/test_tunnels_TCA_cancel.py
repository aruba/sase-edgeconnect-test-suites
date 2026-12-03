import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.tunnels,
    pytest.mark.TestTunnelsTCA_cancel
]
class TestTunnelsTCA(unittest.TestCase):
    """
    Verify functionality of 'Cancel' button in Tunnel TCA
    author:llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        sps = GmsTestGlobals().getTestbed().SPs()
        spsessions = [ApplianceSession(x) for x in sps]
        resetTunnel(spsessions, sps)
        self.page = ConfTunnels()
        time.sleep(2)
        
    def test_tunnelsTCAcancel(self):
        tunn_table = self.page.tb.data()
        tunnelname = tunn_table[0][1]
        self.page.be.icon(attr=self.page.el['icon tca'], attr_partial=False).click(2)
        
        tca_table = self.page.tb(table=self.page.el['section tca'])
        tca_data = tca_table.data()
        
        for i in range(1, len(tca_data)):
            if tca_table.select(column=self.page.el['table tca_hdr_rising_times_to_trigger'],row=i+1)['editable']:
                new_cell = str(random.randint(1,100))
                self.entry_val_orig = {self.page.el['table tca_hdr_rising_times_to_trigger']: new_cell}
                tca_table.set(row=tca_data[i][0] , value=self.entry_val_orig)
                self.step.genStep("Change settings")
                break
        
        self.step.genStep('Click cancel button.')
        self.page.be.button(ui_name=self.page.el['button tca_cancel'], section=self.page.el['section tca']).click(5)
        
        self.step.genStep("Verify the data doesn't change in UI")
        self.page.be.icon(attr=self.page.el['icon tca'], attr_partial=False).click(2)
        exp_table = tca_table.data()
        assert_true(assertRecordsEqual(tca_data, exp_table))
        
        self.step.genStep("Verify the data equal to rest data")
        rest1 = applianceGet(RestURL.TCA_TUNNEL, 'no')
        rest_data = self.page.parseTunnelsTCARest(rest1,tunnelname)
        assert_true(assertRecordsEqual(tca_data, rest_data))
        
    def tearDown(self):
        try:
            #self.page.be.button(ui_name=self.page.el['button close'], section=self.page.el['icon tca']).click(2)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

