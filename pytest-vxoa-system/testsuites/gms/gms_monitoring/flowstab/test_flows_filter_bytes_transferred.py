import pytest
from api.common.gms_dependency import *
import time

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.test_flows_filter_bytes_transferred,
    pytest.mark.skip()
]
class TestFltBytesTransferred(unittest.TestCase):
    """
    Verify the filter Bytes Transferred works correctly
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.ft = FlowsTab()
        menu = Menu()
        menu.open(self.ft.menu_nav[0],self.ft.menu_nav[1])
        tabnav = TabNav()
        tabnav.switch(self.ft.el['text tab_name'])
        tree = DynaTree()
        appname = tree.getAppliances()
        tree.select(appname[random.randint(0,len(appname)-1)])
        
        
        self.ft.be.button(ui_name=self.ft.el['button customize']).click(1)
        for i in [self.ft.el['checkbox customize_out_rx_bytes'],
                  self.ft.el['checkbox customize_out_tx_bytes'],
                  self.ft.el['checkbox customize_inb_tx_bytes'],
                  self.ft.el['checkbox customize_inb_rx_bytes']]:
            self.ft.be.checkbox(ui_name = i, section=self.ft.el['section custom_table']).set(True)
        self.ft.be.button(ui_name=self.ft.el['button ok'], section=self.ft.el['section custom_table']).click(1)
        time.sleep(2)
        self.ft.be.button(ui_name= self.ft.el['button def_total']).click()
        
    def test_FltBytesTransferred(self):
        self.step.genStep("Verify current flows table is empty")
        assert_true(self.ft.verifyCurrFlowsCount())
        self.step.genStep("Generate a flow")
        self.tgnfos = createAllTgInfos()
        sendTrafficsOnPortsByIperf(self.tgnfos[1], self.tgnfos[0], ['21'])
        assert_true(self.ft.verifyCurrFlowsCount(5, 0, 1))
        self.step.genStep("Wait for 8 minutes...")
        time.sleep(480)
        self.step.genStep("Verify total bytes by applying filter 'Bytes Transferred - Total'")
        self.ft.be.button(ui_name=self.ft.el['button def_total']).click(1)
        total_bytes = []
        entries = self.ft.data()[0]
        for i in entries[-5:-1]:
            total_bytes.append(int(i.replace(",", "")))
        total_bytes += [int(x) for x in entries[-1][:-1].split('M\n')]
        self.step.genStep("Verify last 5m bytes by applying filter 'Bytes Transferred - Last 5m'")
        self.ft.be.button(ui_name=self.ft.el['button def_last_5m']).click(1)
        last5m_bytes = []
        entries = self.ft.data()[0]
        for i in entries[-5:-1]:
            last5m_bytes.append(int(i.replace(",", "")))
        last5m_bytes += [int(x) for x in entries[-1][:-1].split('M\n')]
        self.step.genStep("Verify last 5m bytes are smaller than the total bytes")
        for i in range(len(total_bytes)):
            self.step.genInfo("last 5m bytes: %s, total bytes: %s" % (last5m_bytes[i], total_bytes[i]))
            assert_true(last5m_bytes[i] < total_bytes[i])
        
    def tearDown(self):
        try:
            self.step.genStep("Stop the flows")
            abortSendTrafficsByIperf(self.tgnfos[0], self.tgnfos[1])
            clearAllTgInfos(self.tgnfos)
            restoreFlowsFilters()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
