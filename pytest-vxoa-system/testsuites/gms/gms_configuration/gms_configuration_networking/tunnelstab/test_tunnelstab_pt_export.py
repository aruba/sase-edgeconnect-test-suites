import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.test_TunnelstabPtExport
]
class TestTunnelstabPtExport(ReportExportTemp,unittest.TestCase):
    """
    Sel-1413:Verify data of passthrough tunnels can be exported when clicking "Export" button.
    author: bdong
    """
    def init(self):
        self.report = TunnelsTab()
        self.file_name = 'tunnelsReport-%m-%d-%Y.csv'
        self.columns = ([self.report.el['table pt_edit'], self.report.el['table pt_max_bw']], False)

        
    def before(self):
        self.step.genStep('Create default pass through tunnels on appliance A and B.')
        self.spa = ApMgmGlobals.getAppliance()
        self.spb = ApMgmGlobals.getOtherAppliance()
        self.spas = ApplianceSession(self.spa)
        self.spbs = ApplianceSession(self.spb)
        createPtTunnels([self.spas, self.spbs])
        time.sleep(5)

        self.step.genStep('Switch to passthrough tunnel table.')
        self.report.be.button(ui_name=self.report.el['button def_passthrough']).click(2)

    def verifyTable(self):
        self.step.genInfo('Exp header: %s, Act header: %s.' % (self.exp_header, self.act_header))
        assert_equal(self.exp_header, self.act_header)
        for data in self.exp_data:
            for dt in data:
                if dt == True:
                    data[data.index(dt)] = 'true'
                elif dt == False:
                    data[data.index(dt)] = 'false'
                elif dt == 'up - active':
                    data[data.index('up - active')] = 'Up - Active'
        self.step.genInfo('Exp data: %s, Act data: %s.' % (self.exp_data, self.act_data))
        assert_true(assertRecordsEqual(self.exp_data, self.act_data))

    def test_TunnelstabPtExport(self):
        self.reportExportTemp()

    def tearDown(self):
        try:
            self.sel_session.execute(self.rm_downloads)
            self.sel_session.close()
            self.step.genStep('Delete passthrough tunnel and close sessions.')
            self.spas.execute('no interface tunnel ptt1')
            self.spbs.execute('no interface tunnel ptt2')
            self.spas.close()
            self.spbs.close()

            if self.config_req:
                self.report.be.text(ui_name=self.report.el['text def_link_template']).click(10)
                self.restore()
                self.tg.applyTemp(self.tg.activeTemplate())
                self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
